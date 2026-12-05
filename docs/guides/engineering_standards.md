# Инженерные стандарты и SRE (`docs/guides/engineering_standards.md`)

Канонические стандарты надёжности, транспорта и наблюдаемости `pipelac/max-bot-sdk` (К7 и контракт интеграции К5).

## 1. Таймауты, повторные попытки и ограничение скорости

- **Явные таймауты (реализовано):** `CurlHttpClient` принудительно задаёт `CURLOPT_TIMEOUT` (`Config::getTimeout()`, 5–300 с, по умолчанию 30 с) и `CURLOPT_CONNECTTIMEOUT` (`min(timeout, 10)` с), отключает редиректы (`CURLOPT_FOLLOWLOCATION = false`) и проверяет TLS (`CURLOPT_SSL_VERIFYPEER`, `CURLOPT_SSL_VERIFYHOST = 2`).
- **Ограниченные retries и jitter:** `RetryHandler` повторяет только транзиентные сбои (`HTTP 429`, `HTTP 5xx`, `MaxConnectionException`) в пределах `Config::MAX_RETRIES = 10` (по умолчанию 3) с экспоненциальной задержкой до `maxDelayMs = 30 000`.
  - *Фактическое состояние:* `src/Http/RetryHandler.php` использует jitter `±10%` вокруг экспоненциальной задержки.
  - *Целевой стандарт:* при следующей ревизии транспорта перейти на **Full Jitter** (`random_int(0, min(maxDelayMs, baseDelayMs * 2^attempt))`) для снижения риска thundering herd.
- **Rate Limiting:** `src/Http/RateLimiter.php` ограничивает скорость в пределах процесса (по умолчанию 30 req/s согласно лимиту MAX Bot API). При горизонтальном масштабировании на несколько воркеров хост-приложение обязано координировать общий лимит (например, через Redis) или снижать `MAX_BOT_RATE_LIMIT` пропорционально числу воркеров.

## 2. Идемпотентность, Circuit Breakers и Bulkheads

- **Идемпотентность вызовов:** `GET`, `PUT` и `DELETE` операции API идемпотентны; `POST /messages` и `POST /messages/{id}/comments` при сетевом обрыве после доставки на сервер могут создать дубль при автоматическом retry. Для критичных рассылок хост-приложение должно задавать `retries = 0` на уровне `ConfigBuilder` либо реализовать дедупликацию в своей очереди.
- **Circuit Breaker и Bulkhead (обязанность хост-приложения):** SDK не хранит разделяемое межпроцессное состояние. Хост-приложение, оборачивающее `MaxBotSdk\Contracts\ClientInterface`, должно:
  - открывать Circuit Breaker при серии `MAXSDK-API-503` / `MAXSDK-HTTP-002` (например, >= 50% ошибок за 30 с);
  - изолировать пулы воркеров (Bulkheads) для интерактивных ответов на webhook и фоновых рассылок/загрузок файлов.

## 3. Контракт наблюдаемости (К5)

> **Статус К5:** `[У: исполняемый сервис] Неприменимо` — `pipelac/max-bot-sdk` является Composer-библиотекой (`"type": "library"`) без собственного процесса, HTTP-сервера и встроенного OTLP-экспортера. Переменные `OTEL_*` в `.env.example` не добавляются.

При встраивании SDK в исполняемый сервис хост-приложение обязано соблюдать следующий контракт наблюдаемости:

- **Structured / Forensic-логирование:** передавать в `Config` реализацию `MaxBotSdk\Contracts\LoggerInterface`, пишущую Wide-Event JSON (поля `timestamp`, `level`, `service`, `error_code`, `method`, `endpoint`, `status_code`, `duration_ms`, `trace_id`). Для сервисов с жёстким SLA рекомендуется кольцевой буфер **Flight Recorder** со сбросом контекста при ошибке или нарушении SLA.
- **Ноль ПДн и секретов:** SDK маскирует токен через `InputValidator::maskToken()`, но хост-приложение обязано гарантировать отсутствие в логах открытых токенов, `X-Max-Bot-Api-Secret`, текстов сообщений, номеров телефонов и вложений.
- **Запрет отладочного вывода:** в `src/` запрещены `var_dump`, `print_r`, `echo`, `print`, `dd`, `die`, `exit` и пустые `catch (...) {}` (проверяется в pre-commit и CI).
- **Распределённая трассировка (OpenTelemetry):** передача W3C `traceparent` / `tracestate` из хост-приложения поддерживается через кастомную реализацию `HttpClientInterface` или `options['headers']` в `CurlHttpClient::buildHeaders()` (заголовок `Authorization` при этом защищён от перезаписи). При добавлении исполняемого сервиса в будущем обязательны `BatchSpanProcessor`, Span Links для async-очередей, tail-based sampling (100% ошибок и нарушений SLA) и запрет ПДн в атрибутах спанов.

## 4. Применимость условных SRE-требований `[У]`

| Требование | Класс | Статус | Обоснование |
|---|---|---|---|
| `/healthz`, `/readyz`, graceful drain | `[У: исполняемый сервис]` | **Неприменимо** | Библиотека без собственного HTTP-сервера и event loop. |
| Expand-and-Contract миграции БД | `[У: БД]` | **Неприменимо** | SDK stateless и не использует базу данных. |
| FinOps cost breakers | `[У: платные API/облако]` | **Неприменимо** | MAX Bot API не тарифицируется за вызов; защита от перегрузки — `RateLimiter`. |
| Docker-образы по digest | `[У: Docker]` | **Неприменимо** | В репозитории нет `Dockerfile` и контейнерных образов. |
