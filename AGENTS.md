# AGENTS.md — Инженерная конституция `pipelac/max-bot-sdk`

Единый канонический источник правил для ИИ-агентов и разработчиков репозитория `pipelac/max-bot-sdk`.

## 1. Назначение и стек

- **Домен:** PHP SDK (Composer-библиотека, `"type": "library"`, лицензия MIT) для работы с официальным MAX Bot API (`https://platform-api2.max.ru`, OpenAPI v0.0.34).
- **Язык и среда:** PHP `>= 8.1` (`declare(strict_types=1);`), расширения `ext-json`, `ext-mbstring`, `ext-curl`. Ноль runtime-зависимостей Composer.
- **Инструменты качества (dev):** PHPUnit `^10.5`, PHPStan `^1.12` (level 9, `src/`), PHP-CS-Fixer `^3.0` (`@PER-CS2.0`), Composer (`validate --strict`, `audit`), Python 3 (кроссплатформенные валидаторы документации и хуков).
- **Границы применимости [У]:** SDK — клиентская библиотека, а не исполняемый сервис:
  - **К5 (runtime-наблюдаемость сервиса):** Неприменимо (логирование делегировано потребителю через `src/Contracts/LoggerInterface.php`).
  - **RFC 9457 (`problem_details.schema.json`):** Неприменимо (нет собственного HTTP-сервера).
  - **Zero Float Money, БД-миграции, `/healthz`, Canary, FinOps, Docker:** Неприменимо.
- **Язык:** русский для документации, PHPDoc, сообщений исключений и описаний PR; технические термины и типы коммитов — на английском.

## 2. Карта источников истины

При расхождении документации с кодом и манифестами истиной считаются код и манифесты.

| Область | Канонический владелец |
|---|---|
| Пакет, зависимости, PHP-версия, скрипты | [composer.json](composer.json) |
| Статический анализ (PHPStan L9) | [phpstan.neon](phpstan.neon) |
| Конфигурация тестов (PHPUnit 10.5) | [phpunit.xml.dist](phpunit.xml.dist) |
| Код-стайл (PER-CS 2.0) | [.php-cs-fixer.dist.php](.php-cs-fixer.dist.php) |
| Обзор SDK и пользовательские гайды | [README.md](README.md) |
| Карта документации (Map & Status, Diátaxis) | [docs/README.md](docs/README.md) |
| Каноническая структура каталогов | [docs/guides/repository_structure.md](docs/guides/repository_structure.md) |
| Стандарты живой документации | [docs/guides/documentation_standards.md](docs/guides/documentation_standards.md) |
| Реестр кодов ошибок и JSON-схемы (К4) | [contracts/README.md](contracts/README.md), [contracts/error_codes.json](contracts/error_codes.json) |
| Стандарты тестирования (К6) | [docs/guides/testing_and_evals.md](docs/guides/testing_and_evals.md) |
| Инженерные стандарты, SRE и контракт К5 (К7) | [docs/guides/engineering_standards.md](docs/guides/engineering_standards.md) |
| Модель данных, 152-ФЗ, AppSec и Runbooks (К7) | [docs/architecture/data_model_and_retention.md](docs/architecture/data_model_and_retention.md), [docs/security/README.md](docs/security/README.md), [docs/runbooks/README.md](docs/runbooks/README.md) |
| Релизы, SBOM и supply chain (К7) | [docs/guides/release_management.md](docs/guides/release_management.md), [.php-version](.php-version), [.github/dependabot.yml](.github/dependabot.yml) |
| Журнал архитектурных решений (MADR ADR) | [docs/adr/README.md](docs/adr/README.md) |
| История релизов (SemVer) | [CHANGELOG.md](CHANGELOG.md) |
| Процесс внесения вклада | [CONTRIBUTING.md](CONTRIBUTING.md) |
| Политика безопасности и SLA | [SECURITY.md](SECURITY.md) |
| Переменные окружения (12-Factor) | [.env.example](.env.example) |
| Восстановление окружения | [scripts/restore-workspace.sh](scripts/restore-workspace.sh), [scripts/restore-workspace.ps1](scripts/restore-workspace.ps1) |
| Автоматические гейты и хуки (К8) | [.githooks/README.md](.githooks/README.md), [scripts/validate-docs.py](scripts/validate-docs.py), [scripts/pre-commit-check.py](scripts/pre-commit-check.py), [.github/workflows/ci.yml](.github/workflows/ci.yml) |
| Агентные навыки и хэш-лок | [.agents/README.md](.agents/README.md), [.agents/skills/skills-lock.json](.agents/skills/skills-lock.json) |

## 3. Команды верификации

```bash
composer validate --strict
composer test
composer analyse
composer cs-check
python scripts/validate-docs.py
python scripts/pre-commit-check.py --all --no-php-tools
composer audit --no-interaction
```

## 4. Git-workflow

- **Основная ветка:** `master`. Вся разработка ведётся в отдельных ветках (`feat/...`, `fix/...`, `docs/...`, `chore/...`).
- **Remotes:** `origin` (GitHub `pipelac/max-bot-sdk`, дополнительный push на зеркало `git.beirel.ru/bzd/max-bot-sdk`).
- **Формат коммитов:** Conventional Commits (`<type>(<scope>): <subject>`). Для `feat`, `fix` и breaking-изменений (`!`) обязателен трейлер `Release-Note: <описание>` (или `Release-Note: none`).
- **Атомарность:** один логический контур или задача — один коммит; запрещён попутный рефакторинг вне области задачи.

## 5. Границы полномочий: Always / Ask First / Never

### Always (выполнять без дополнительного запроса)

- Соблюдать `declare(strict_types=1);`, `final` для leaf-классов и DTO, иммутабельность `Config` и DTO, DI через конструктор.
- Запускать `composer validate --strict`, `composer test`, `composer analyse`, `composer cs-check` перед коммитом изменений PHP-кода.
- Обновлять релевантную документацию, тесты и `CHANGELOG.md` в том же коммите/PR, что и код.
- Подкреплять выводы аудита ссылками вида `файл:строка` и фактическим выводом команд.

### Ask First (обязательное явное подтверждение человека)

- `git push`, создание релизных тегов и любые мутации удалённого хостинга (branch protection, настройки CI/Secrets, Packagist).
- Удаление или перемещение существующих публичных файлов/классов и любые breaking changes публичного API SDK.
- Изменение поведения существующих CI-джобов (`phpunit`, `phpstan`, `code-style`).
- Добавление новых runtime- или тяжёлых dev-зависимостей в `composer.json`, либо изменение политики `composer.lock`.

### Never (строгий запрет)

- Коммитить секреты, `.env`, `cfg/config.ini`, приватные ключи, дампы, бинарники, ПДн и абсолютные локальные пути.
- Обходить git-хуки (`--no-verify`) или отключать проверки PHPStan/PHPUnit/CS-Fixer для сокрытия ошибок.
- Отключать `verify_ssl` по умолчанию или логировать необработанный `MAX_BOT_TOKEN` / содержимое пользовательских сообщений.
- Читать или подключать файлы за пределами корня Git-репозитория (например, родительские `ssh_keys/` или чужие `.gemini/`).
- Писать фиктивные тесты без реальных проверок ради цифры покрытия.

## 6. P0-инварианты (не нарушаются ни при каких условиях)

1. **Zero Plaintext Secrets:** секреты (`MAX_BOT_TOKEN`, webhook secret) передаются только через `.env` (в `.gitignore`), CI Variables или защищённое хранилище. В логах токен маскируется (`InputValidator::maskToken()`). Сравнение секретов и подписей выполняется строго в постоянное время (`hash_equals()` в `WebhookHandler::verifySecret()`).
2. **Zero Falsified Defaults:** при сбое, невалидном входе или отсутствии обязательных данных возвращается `null` (nullable getter / `UpdateType::tryFrom()`) либо выбрасывается специализированное исключение иерархии `MaxException` (`MaxApiException`, `MaxConfigException`, `MaxConnectionException`, `MaxFileException`, `MaxValidationException`). Подмена сбоя фиктивными `'ok'`, `'up'`, `true` или `0` запрещена.
3. **Zero Float Money [У: Неприменимо]:** в SDK отсутствуют денежные операции; при их появлении в будущем запрещён `float` (допустимы только целочисленные минорные единицы или `bcmath`).
4. **Безопасный тестовый контур:** базовый набор тестов (`tests/Unit/`) на 100% offline и использует `MockHttpClient`. Любые будущие live-тесты с мутациями допускаются строго по opt-in через выделенные `MAX_TEST_BOT_TOKEN` / `MAX_TEST_CHAT_ID` с гарантированным удалением созданных сущностей в `finally`, никогда на продакшн-токене `MAX_BOT_TOKEN`.
5. **Изоляция legacy- и черновых зон:** ветка `1.x` (PHP 5.6+) снята с поддержки и не возвращается; `docs/refactoring/` остаётся вне Git; устаревшие методы (`Members::addMembers()`) сохраняют `@deprecated` и `E_USER_DEPRECATED` до следующего мажорного релиза.
6. **Docs-with-Code:** изменение публичного контракта, кодов ошибок, конфигурации или процесса сборки обновляет документацию в том же коммите.

## 7. Progressive Disclosure (подключение контекста по задаче)

- Правила для тонких якорей IDE: [GEMINI.md](GEMINI.md), [.agents/rules/rules.md](.agents/rules/rules.md).
- Профильные навыки (загружать только при совпадении с задачей):
  - Разработка PHP 8.1+ / DTO / ресурсы: [.agents/skills/php-engineering/SKILL.md](.agents/skills/php-engineering/SKILL.md)
  - TDD и проектирование тестов: [.agents/skills/tdd-workflow/SKILL.md](.agents/skills/tdd-workflow/SKILL.md)
  - Финальная верификация перед коммитом/PR: [.agents/skills/verification-loop/SKILL.md](.agents/skills/verification-loop/SKILL.md)
  - Аудит структуры и зависимостей: [.agents/skills/repo-scan/SKILL.md](.agents/skills/repo-scan/SKILL.md)
