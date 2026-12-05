# Операционные Runbooks (`docs/runbooks/`)

Локальный контракт каталога процедур диагностики, реагирования и восстановления `pipelac/max-bot-sdk` (К7).

## Разрешено

- Пошаговые диагностические и аварийные руководства, напрямую привязанные к кодам [contracts/error_codes.json](../../contracts/error_codes.json) и процедурам релиза.

## Запрещено

- Оставлять коды ошибок `severity: error|critical` в `contracts/error_codes.json` без существующего runbook в этом каталоге.
- Включать реальные токены, учётные данные или необратимые команды без шага проверки.

## Карта Runbooks и кодов ошибок

| Runbook | Покрываемые подсистемы и коды |
|---|---|
| [api_and_network_errors.md](api_and_network_errors.md) | `MAXSDK-HTTP-001..003`, `MAXSDK-API-200`, `MAXSDK-API-400..503`, `MAXSDK-API-900` |
| [config_validation_and_files.md](config_validation_and_files.md) | `MAXSDK-CFG-001..003`, `MAXSDK-VAL-001..003`, `MAXSDK-FILE-001..002`, `MAXSDK-WH-001..002` |
| [rollback_and_dr.md](rollback_and_dr.md) | Откат релиза Packagist/Git, восстановление зеркал GitHub и `git.beirel.ru` |
