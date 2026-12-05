# Runbook: Ошибки конфигурации, валидации, файлов и webhook (`docs/runbooks/config_validation_and_files.md`)

Пошаговая диагностика и устранение ошибок подсистем `CFG`, `VAL`, `FILE`, `WH` из [contracts/error_codes.json](../../contracts/error_codes.json).

## 1. Ошибки конфигурации (`MAXSDK-CFG-001..003`)

- **`MAXSDK-CFG-001` (Critical):** проверьте экспорт `MAX_BOT_TOKEN` в процессе PHP (`getenv('MAX_BOT_TOKEN')`) или наличие `token` в секции `[max]` файла `cfg/config.ini`. Убедитесь, что не используется шаблон `REPLACE_WITH_YOUR_BOT_TOKEN`.
- **`MAXSDK-CFG-002` (Error):** сверьте значения с [contracts/config.schema.json](../../contracts/config.schema.json): `timeout` `5–300`, `retries` `0–10`, `rate_limit` `1–100`.
- **`MAXSDK-CFG-003` (Error):** проверьте путь, синтаксис INI и права чтения `cfg/config.ini` для пользователя PHP; для контейнеров и production переходите на `Config::fromEnvironment()`.

## 2. Ошибки входной валидации (`MAXSDK-VAL-001..003`)

- **`MAXSDK-VAL-001`:** проверьте длину текста (`<= 4000` символов UTF-8), формат `messageId` (`^(mid\.)?[a-zA-Z0-9_-]+$`), `chatLink` (`<= 255` символов, алиас без пробелов), `count` (`1–100`).
- **`MAXSDK-VAL-002`:** укажите публичный URL со схемой `https://` при вызове `Subscriptions::subscribe()`.
- **`MAXSDK-VAL-003`:** сократите inline-клавиатуру до лимитов MAX API (`<= 210` кнопок, `<= 30` рядов, `<= 7` кнопок в ряду) или внедрите постраничную навигацию.

## 3. Ошибки загрузки файлов (`MAXSDK-FILE-001..002`)

- **`MAXSDK-FILE-001`:** проверьте `is_file($filePath)` и права чтения перед вызовом `Uploads::uploadFile()`, а также отсутствие ограничений `open_basedir`.
- **`MAXSDK-FILE-002`:**
  1. Убедитесь, что `POST /uploads` вернул валидный `url` (и при загрузке `video`/`audio` — предварительный `token`, используемый как fallback при не-JSON ответе CDN).
  2. Проверьте таймаут (`MAX_BOT_TIMEOUT >= 60` для больших файлов) и лимиты `sys_get_temp_dir()` при загрузке из памяти (`contents`).
  3. При повторении сбоя проверьте поддерживаемый MIME-тип и размер файла по документации [docs/04-file-uploads.md](../04-file-uploads.md).

## 4. Ошибки входящих webhook (`MAXSDK-WH-001..002`)

- **`MAXSDK-WH-001`:** убедитесь, что хост-приложение читает сырое тело `php://input` целиком, Content-Type — `application/json`, а структура соответствует [contracts/webhook_update.schema.json](../../contracts/webhook_update.schema.json). Отклоните невалидный запрос с HTTP 400.
- **`MAXSDK-WH-002` (Critical):**
  1. Немедленно верните HTTP 401/403 и **не** вызывайте `parseUpdate()`.
  2. Сверьте заголовок `X-Max-Bot-Api-Secret` с секретом, переданным при `Subscriptions::subscribe()`.
  3. При серии отказов от посторонних IP — заблокируйте источник на WAF и выполните ротацию секрета согласно [secrets_and_break_glass.md](../security/secrets_and_break_glass.md).
