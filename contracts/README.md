# Контракты и схемы (`contracts/`)

Локальный контракт каталога машиночитаемых спецификаций Contract-First для `pipelac/max-bot-sdk`.

## Разрешено

- [error_codes.json](error_codes.json) — канонический реестр кодов ошибок SDK (`MAXSDK-<SUBSYSTEM>-<CODE>`) с привязкой к исключениям и runbooks.
- [error_codes.schema.json](error_codes.schema.json) — JSON Schema (Draft 2020-12) валидации реестра кодов ошибок.
- [config.schema.json](config.schema.json) — JSON Schema конфигурации SDK (`Config` / `ConfigBuilder` / `.env` / INI).
- [webhook_update.schema.json](webhook_update.schema.json) — JSON Schema входящего события `Update` (19 типов `UpdateType` из OpenAPI v0.0.34).

## Условные контракты `[У]`

- **RFC 9457 (`problem_details.schema.json`, `application/problem+json`) — `[У: HTTP API] Неприменимо`:**
  `pipelac/max-bot-sdk` является клиентской PHP-библиотекой (HTTP-клиент к внешнему MAX Bot API) и не экспонирует собственный HTTP API. Внешний API MAX возвращает ошибки в формате `SimpleQueryResult` (`code`, `message`).

## Запрещено

- Дублировать коды ошибок или оставлять записи `severity: error|critical` без ссылки на существующий runbook в `docs/runbooks/`.
- Изменять поля схем без синхронизации с `src/Config.php`, `src/DTO/Update.php`, `src/Enum/UpdateType.php` и `src/Exception/*`.
- Хранить реальные секреты или ПДн в примерах и фикстурах схем.

## Автоматическая валидация

Все JSON-контракты, уникальность кодов и существование runbooks автоматически проверяются в pre-commit и CI скриптом `scripts/validate-docs.py`.
Каноническая структура: [docs/guides/repository_structure.md](../docs/guides/repository_structure.md).
