# Матрица RBAC и управление доступом (`docs/security/rbac_and_access.md`)

Модель разграничения доступа для разработки, публикации и эксплуатации `pipelac/max-bot-sdk` (К7).

## 1. RBAC репозитория, CI и публикаций

| Роль | GitHub (`master`) | PR Review (`CODEOWNERS`) | Релизные теги / Packagist | Настройки CI / Secrets | Зеркало `git.beirel.ru` |
|---|---|---|---|---|---|
| **Owner / Maintainer (`@pipelac`)** | Merge через защищённый PR (требуется зелёный CI) | Обязательный аппрувер | Создание тегов `v*`, публикация | Управление секретами и branch protection | Синхронизация зеркала |
| **Contributor** | Только чтение / fork | Нет прав аппрува | Нет | Нет | Нет |
| **CI Bot (`GITHUB_TOKEN`)** | Чтение (`contents: read`) | Статус-чеки | Нет (без `contents: write` в базовых джобах) | Только чтение переданных env | Нет |
| **Dependabot** | Создание PR (`build(deps)`, `ci(deps)`) | Нет | Нет | Нет | Нет |

### Базовые меры защиты репозитория (рекомендуемые к включению)

- Включить **Branch Protection** на `master`: запретить прямой push и force-push, требовать обязательный зелёный CI и review от `@pipelac` ([CODEOWNERS](../../CODEOWNERS)).
- Ограничить `permissions` в GitHub Actions до принципа наименьших привилегий (`contents: read`).
- Включить 2FA (TOTP / WebAuthn) на аккаунтах GitHub, `git.beirel.ru` и Packagist.

## 2. Принцип наименьших привилегий для бота MAX (хост-приложение)

При назначении прав боту в чатах и каналах MAX через `Members::setAdmins()` (`src/Enum/ChatAdminPermission.php`) выдавать **только минимально необходимый набор прав**:

- Информационный бот (чтение/ответы): не выдавать права администратора.
- Бот-модератор канала: только `write`, `delete_messages`, `pin_message` без `add_admins` и `change_chat_info`.
- Тестовый бот для opt-in интеграции: отдельный токен `MAX_TEST_BOT_TOKEN` и изолированный тестовый чат `MAX_TEST_CHAT_ID`; продакшн-токен `MAX_BOT_TOKEN` в тестах запрещён.
