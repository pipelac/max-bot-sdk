# Runbook: Ошибки сети, TLS и MAX Bot API (`docs/runbooks/api_and_network_errors.md`)

Пошаговая диагностика и восстановление для подсистем `HTTP` и `API` из [contracts/error_codes.json](../../contracts/error_codes.json).

## 1. Сетевые и TLS-ошибки (`MAXSDK-HTTP-001..003`)

### `MAXSDK-HTTP-001` — Ошибка инициализации cURL

1. Проверьте расширение PHP: `php -m | grep -i curl`.
2. Проверьте лимит файловых дескрипторов (`ulimit -n`) и потребление памяти PHP-процесса.
3. Перезапустите PHP-FPM / воркер после устранения утечки дескрипторов.

### `MAXSDK-HTTP-002` — Сетевой таймаут / обрыв соединения

1. Проверьте DNS и HTTPS-доступность `platform-api2.max.ru` (и резервного `platform-api.max.ru`) с целевого сервера.
2. Убедитесь, что `MAX_BOT_TIMEOUT` (`5–300` с) адекватен нагрузке (для загрузки медиа рекомендуется `>= 60` с), а `MAX_BOT_RETRIES` >= `3`.
3. Проверьте правила исходящего файрвола / корпоративного прокси.

### `MAXSDK-HTTP-003` — Ошибка проверки TLS (`cURL error 60`)

1. **Никогда не отключайте `verify_ssl` в production.**
2. Установите корневой и промежуточный сертификаты **ГУЦ Минцифры РФ** в доверенное хранилище ОС (на Debian/Ubuntu: поместите `.crt` в `/usr/local/share/ca-certificates/` и выполните `update-ca-certificates`; проверьте `curl.cainfo` / `openssl.cafile` в `php.ini`).
3. Повторите проверку `bot()->getMe()` с `verify_ssl = true`.

## 2. Ошибки MAX Bot API (`MAXSDK-API-*`)

### `MAXSDK-API-401` (Critical) — Ошибка аутентификации

1. Проверьте, что в `MAX_BOT_TOKEN` нет лишних пробелов/переносов строк и используется актуальный токен.
2. Сверьте маску токена из логов (`InputValidator::maskToken()`, последние 6 символов) с эталонным секретом в Vault.
3. Если токен был отозван или скомпрометирован — выполните [secrets_and_break_glass.md](../security/secrets_and_break_glass.md).

### `MAXSDK-API-403` / `MAXSDK-API-404` / `MAXSDK-API-405` / `MAXSDK-API-400`

1. Прочитайте структурированные поля `MaxApiException`: `getStatusCode()`, `getErrorCode()`, `getDescription()`.
2. Для `403`: проверьте, что бот добавлен в чат/канал и обладает требуемыми правами `ChatAdminPermission`.
3. Для `404`: проверьте существование `chat_id` / `message_id` / `comment_id`.
4. Для `405`: убедитесь, что используется актуальная версия SDK `2.4.x` и корректный домен `platform-api2.max.ru`.

### `MAXSDK-API-200` — Бизнес-ошибка в `SimpleQueryResult` (`success: false`)

1. Проверяйте `$result->hasError()` / `!$result->isSuccess()` и логируйте машиночитаемый код `$result->getCode()` (например, `chat.denied`, `not.found`).
2. Не трактуйте HTTP 200 с `success: false` как успешную доставку.

### `MAXSDK-API-429` — Превышение Rate Limit

1. Проверьте количество параллельных воркеров, использующих один токен бота: суммарный RPS не должен превышать 30 req/s.
2. Уменьшите `MAX_BOT_RATE_LIMIT` на каждом воркере и включите распределённое троттлинг-окно в хост-приложении.

### `MAXSDK-API-500` / `MAXSDK-API-503` — Сбой на стороне MAX

1. Убедитесь, что `RetryHandler` включён (`retries >= 3`).
2. Активируйте Circuit Breaker на стороне хост-приложения и переведите некритичные рассылки в отложенную очередь.

### `MAXSDK-API-900` — Некорректный JSON в ответе

1. Проверьте, не возвращает ли промежуточный прокси/WAF HTML-страницу ошибки вместо JSON.
2. Проверьте корректность `baseUrl` в `CurlHttpClient` и повторите диагностический запрос без логирования токена.
