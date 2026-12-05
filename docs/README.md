# Документация `pipelac/max-bot-sdk` (Map & Status)

Единая навигационная карта репозитория по модели **Living Docs Governance** и системе **Diátaxis**.

## 4 непересекающиеся роли документации

| Роль | Канонический владелец | Назначение |
|---|---|---|
| **Constitution** | [AGENTS.md](../AGENTS.md) | Правила, команды верификации, P0-инварианты, Always / Ask First / Never |
| **Map** | [docs/README.md](README.md), [docs/guides/repository_structure.md](guides/repository_structure.md) | Навигация по документам (Diátaxis) и границы каталогов |
| **Status + Delete-Zone** | Раздел «Статус и Delete-Zone» ниже | Жизненный цикл документов, кандидаты на архивирование и удаление |
| **History** | [docs/adr/README.md](adr/README.md), [CHANGELOG.md](../CHANGELOG.md) | Архитектурные решения (MADR ADR) и хронология релизов (SemVer) |

## Навигация по Diátaxis

### Tutorials (Обучение)

- [01-getting-started.md](01-getting-started.md) — установка, быстрый старт, способы конфигурации.
- [07-examples.md](07-examples.md) — сквозные примеры ботов (эхо-бот, клавиатуры, файлы, polling, модерация).

### How-To Guides (Практические руководства)

- [02-working-with-messages.md](02-working-with-messages.md) — отправка, редактирование, удаление и пагинация сообщений.
- [03-webhooks-and-polling.md](03-webhooks-and-polling.md) — настройка webhook, проверка секрета и long polling.
- [04-file-uploads.md](04-file-uploads.md) — загрузка изображений, видео, аудио и файлов.
- [05-error-handling.md](05-error-handling.md) — обработка исключений SDK и кодов ошибок MAX Bot API.
- [06-advanced-features.md](06-advanced-features.md) — кастомный HTTP-клиент, PSR-3 логгер, rate limiter, клавиатуры.
- [08-comments.md](08-comments.md) — полный CRUD по Comments API для каналов.
- Операционные Runbooks: [runbooks/README.md](runbooks/README.md), [api_and_network_errors.md](runbooks/api_and_network_errors.md), [config_validation_and_files.md](runbooks/config_validation_and_files.md), [rollback_and_dr.md](runbooks/rollback_and_dr.md).

### Reference (Справочники и контракты)

- [guides/README.md](guides/README.md) — индекс инженерных руководств и стандартов.
- [guides/repository_structure.md](guides/repository_structure.md) — каноническая структура каталогов и границы зависимостей.
- [guides/documentation_standards.md](guides/documentation_standards.md) — стандарты Living Docs Governance, Diátaxis и гигиены Markdown.
- [guides/testing_and_evals.md](guides/testing_and_evals.md) — пирамида тестов, пороги покрытия, детерминизм, property/mutation-политика (К6).
- [guides/engineering_standards.md](guides/engineering_standards.md) — SRE-стандарты, таймауты, retry, идемпотентность и контракт наблюдаемости К5 (К7).
- [guides/release_management.md](guides/release_management.md) — SemVer, CycloneDX SBOM, лицензии и supply chain (К7).
- Безопасность (AppSec, К7): [security/README.md](security/README.md), [rbac_and_access.md](security/rbac_and_access.md), [stride_threat_model.md](security/stride_threat_model.md), [secrets_and_break_glass.md](security/secrets_and_break_glass.md).
- Локальные контракты каталогов: [src/README.md](../src/README.md), [tests/README.md](../tests/README.md), [cfg/README.md](../cfg/README.md), [contracts/README.md](../contracts/README.md), [scripts/README.md](../scripts/README.md), [.githooks/README.md](../.githooks/README.md), [.agents/README.md](../.agents/README.md).
- Машиночитаемые контракты (К4): [contracts/error_codes.json](../contracts/error_codes.json), [contracts/config.schema.json](../contracts/config.schema.json), [contracts/webhook_update.schema.json](../contracts/webhook_update.schema.json).
- Базовые документы корня: [README.md](../README.md), [CONTRIBUTING.md](../CONTRIBUTING.md), [SECURITY.md](../SECURITY.md), [CHANGELOG.md](../CHANGELOG.md).

### Explanation & History (Объяснения и решения)

- Архитектура и данные: [architecture/README.md](architecture/README.md), [architecture/data_model_and_retention.md](architecture/data_model_and_retention.md).
- [adr/README.md](adr/README.md) — журнал архитектурных решений (MADR).
- [adr/0001-enterprise-foundation.md](adr/0001-enterprise-foundation.md) — ADR-0001: внедрение инженерного фундамента Tier-1 Enterprise для `pipelac/max-bot-sdk`.

## Статус и Delete-Zone

| Документ | Статус | Комментарий / условие удаления |
|---|---|---|
| `docs/01..06`, `docs/07-examples.md`, `docs/08-comments.md` | Актуален | Синхронизированы с v2.4.0 (OpenAPI v0.0.34). |
| [docs/07-comments.md](07-comments.md) | **Delete-Zone** | Устаревший stub-редирект на [08-comments.md](08-comments.md). Сохранён ради обратной совместимости ссылок; кандидат на удаление в мажорном релизе `v3.0.0`. |
| [docs/REQUIREMENTS.md](REQUIREMENTS.md) | **Архивный (snapshot v2.0)** | Исторический чек-лист первоначального рефакторинга (часть чисел устарела, актуальные стандарты живут в `docs/guides/`). Не использовать как источник истины; кандидат на архивирование/удаление в `v3.0.0`. |
| `docs/refactoring/` (вне Git) | **Исключён (`.gitignore`)** | Локальные черновики рефакторинга; никогда не коммитятся. |
