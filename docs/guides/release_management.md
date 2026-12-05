# Управление релизами и цепочкой поставок (`docs/guides/release_management.md`)

Канонический регламент версионирования, публикаций, SBOM и лицензий для `pipelac/max-bot-sdk` (К7).

## 1. Семантическое версионирование (SemVer 2.0.0)

- Релизы оформляются Git-тегами формата `vMAJOR.MINOR.PATCH` (актуальная линейка `v2.x`, см. [CHANGELOG.md](../../CHANGELOG.md)).
- **MAJOR:** breaking changes публичных интерфейсов (`src/Contracts/`), сигнатур ресурсов/DTO, удаление `@deprecated` методов (например, `Members::addMembers()`), повышение минимальной версии PHP.
- **MINOR:** обратно совместимые новые методы, ресурсы, поля DTO, новые значения `UpdateType` (с аннотацией `@since X.Y.0`).
- **PATCH:** исправления ошибок, патчи безопасности, актуализация документации и схем.
- **Canary `[У: исполняемый сервис]` — Неприменимо:** для Composer/Packagist-библиотеки вместо канареечного трафика используются pre-release теги SemVer (`v2.5.0-rc.1`) для предварительной проверки потребителями.

## 2. Коммиты, Release-Notes и CHANGELOG

- Все коммиты следуют **Conventional Commits** (`feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `build`, `ci`, `chore`, `revert`).
- Для заметных пользователю изменений (`feat`, `fix`, breaking `!`) обязателен трейлер `Release-Note: <описание>` (или `Release-Note: none`).
- Перед тегированием релиза актуализируется `CurlHttpClient::SDK_VERSION`, [CHANGELOG.md](../../CHANGELOG.md), `contracts/error_codes.json` (`sdk_version`) и бейдж версии в [README.md](../../README.md).

## 3. Supply Chain, SBOM и политика лицензий

- **Toolchain pinning:** целевая базовая версия PHP зафиксирована в [.php-version](../../.php-version) (`8.1`); матрица CI проверяет PHP `8.1`, `8.2`, `8.3`.
- **Политика `composer.lock`:** файл исключён из Git (канон Packagist для `"type": "library"` — см. [ADR-0001](../adr/0001-enterprise-foundation.md)). Целостность зависимостей контролируется через `composer validate --strict`, `composer audit`, еженедельные PR от [.github/dependabot.yml](../../.github/dependabot.yml) и zero runtime-зависимостей в `require`.
- **SBOM (CycloneDX):** CI генерирует CycloneDX JSON SBOM (`sbom.cdx.json`) через Syft (`anchore/sbom-action`) и публикует его как артефакт сборки на каждый push/PR и релиз.
- **Политика лицензий:**
  - Лицензия SDK: **MIT** ([LICENSE](../../LICENSE)).
  - Разрешённые лицензии для dev- и будущих зависимостей: `MIT`, `BSD-2-Clause`, `BSD-3-Clause`, `Apache-2.0`, `ISC`.
  - Запрещённые (copyleft) лицензии: `GPL-*`, `AGPL-*`, `SSPL-*`.
- **Docker-образы по digest `[У: Docker]`:** Неприменимо (контейнерные образы в репозитории отсутствуют).

## 4. Remotes и синхронизация CI

- `origin` настроен на fetch/push в `github.com/pipelac/max-bot-sdk.git` и дополнительный push на зеркало `git.beirel.ru/bzd/max-bot-sdk.git`.
- Основной CI выполняется в GitHub Actions ([.github/workflows/ci.yml](../../.github/workflows/ci.yml)).
- **Критерий добавления `.gitlab-ci.yml`:** файл не создаётся до явного подтверждения наличия и конфигурации PHP GitLab Runner на `git.beirel.ru`, чтобы исключить ложно-красные пайплайны.
- **Откат релиза:** см. [docs/runbooks/rollback_and_dr.md](../runbooks/rollback_and_dr.md).
