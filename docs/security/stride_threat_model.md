# Модель угроз STRIDE (`docs/security/stride_threat_model.md`)

Анализ угроз AppSec для реальных компонентов `pipelac/max-bot-sdk` (К7).

## Границы доверия (Trust Boundaries)

1. **Хост-приложение <-> SDK (`Config`, `Client`, `Resource/*`):** недоверенный пользовательский ввод в текстах, ID и путях файлов; доверенные секреты из `.env` / Vault.
2. **SDK (`CurlHttpClient`, `Uploads`) <-> MAX Bot API / CDN (`platform-api2.max.ru`):** внешняя сеть HTTPS (TLS + сертификаты ГУЦ Минцифры РФ).
3. **Внешний HTTP-клиент <-> `WebhookHandler`:** недоверенный входящий JSON и заголовок `X-Max-Bot-Api-Secret`.
4. **Цепочка поставок (`composer.json`, GitHub Actions, Packagist):** сторонние dev-инструменты и действия CI.

## Матрица угроз STRIDE

| Категория | Угроза в контексте SDK | Затронутый компонент | Текущие меры защиты | Остаточный риск / рекомендация |
|---|---|---|---|---|
| **S — Spoofing** | Подделка входящего webhook-запроса от имени MAX API | `src/Utils/WebhookHandler.php` | Timing-safe `verifySecret()` через `hash_equals()` (`WebhookHandler.php:38`), запрет пустых секретов | Хост-приложение обязано проверять заголовок до вызова `parseUpdate()` и отклонять запросы без секрета (`MAXSDK-WH-002`). |
| **T — Tampering** | MITM-перехват трафика или подмена заголовка `Authorization` / открытый редирект | `src/Http/CurlHttpClient.php`, `src/Config.php` | `verify_ssl = true` по умолчанию (`CURLOPT_SSL_VERIFYPEER`, `VERIFYHOST = 2`), `CURLOPT_FOLLOWLOCATION = false`, защита `Authorization` от перезаписи в `buildHeaders()` | Запретить `withVerifySsl(false)` в production (установить сертификат ГУЦ Минцифры РФ). |
| **T — Tampering** | Path traversal / инъекция параметров в URL или `messageId`/`chatLink` | `src/Utils/InputValidator.php`, `src/Resource/Uploads.php` | Регулярные валидаторы `validateMessageId()`, `validateChatLink()`, проверка `is_file`/`is_readable` | Хост-приложение обязано проверять допустимый базовый каталог при передаче `$filePath` от пользователя. |
| **R — Repudiation** | Отсутствие трассируемости критических отказов API и смены токенов | `src/ResponseDecoder.php`, `src/Contracts/LoggerInterface.php` | Структурированный контекст в `ResponseDecoder::handleError()` (`method`, `endpoint`, `status_code`, `error_code`) | Передавать PSR-3 JSON-логгер с `request_id`/`trace_id` без ПДн (см. [engineering_standards.md](../guides/engineering_standards.md)). |
| **I — Information Disclosure** | Утечка `MAX_BOT_TOKEN` в Git, логах или стектрейсах; утечка временных файлов загрузки | `src/Config.php`, `src/Http/CurlHttpClient.php`, `.gitignore` | `InputValidator::maskToken()`, `.env` и `cfg/config.ini` в `.gitignore`, очистка `tempFiles` в `finally`, gitleaks в CI | Запретить дамп объекта `Config` (`var_dump`/`print_r`) и логирование тел сообщений с ПДн. |
| **D — Denial of Service** | Исчерпание квоты MAX API (429), зависание на бесконечном сетевом вызове или переполнение памяти при загрузке файлов | `src/Http/RateLimiter.php`, `src/Http/RetryHandler.php`, `src/Http/CurlHttpClient.php` | `RateLimiter` (30 req/s), `RetryHandler` (макс. 10 повторов, cap 30 с), явные `CURLOPT_TIMEOUT`/`CONNECTTIMEOUT`, стриминг через `CURLFile` | Внедрить Circuit Breaker и распределённый rate-limiter в многопроцессных хост-приложениях; ограничить размер входящего webhook body на веб-сервере. |
| **E — Elevation of Privilege** | Компрометация dev-зависимости или GitHub Action (supply chain) | `composer.json`, `.github/workflows/ci.yml` | Ноль runtime-зависимостей, `composer audit`, Dependabot, CycloneDX SBOM, минимальные `permissions` CI | Закреплять сторонние GitHub Actions, проверять PR Dependabot перед слиянием. |
