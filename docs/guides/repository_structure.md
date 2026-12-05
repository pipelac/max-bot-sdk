# Каноническая структура репозитория

Документ определяет назначение каталогов `pipelac/max-bot-sdk`, правила размещения файлов и границы зависимостей.

## Дерево верхнего уровня

| Каталог / файл | Назначение | Локальный контракт |
|---|---|---|
| `src/` | Исходный код PHP SDK (`MaxBotSdk\*`, PSR-4) | [src/README.md](../../src/README.md) |
| `tests/` | Автоматические тесты PHPUnit (`MaxBotSdk\Tests\*`) | [tests/README.md](../../tests/README.md) |
| `cfg/` | Пример INI-конфигурации (`config.ini.example`) | [cfg/README.md](../../cfg/README.md) |
| `contracts/` | Реестр кодов ошибок и JSON-схемы (Contract-First) | [contracts/README.md](../../contracts/README.md) |
| `docs/` | Пользовательская и инженерная документация, ADR, AppSec, Runbooks | [docs/README.md](../README.md) |
| `docs/guides/` | Инженерные стандарты и регламенты | [docs/guides/README.md](README.md) |
| `docs/architecture/` | Модель данных, классификация и 152-ФЗ | [docs/architecture/README.md](../architecture/README.md) |
| `docs/security/` | RBAC, STRIDE, ротация секретов, Break-Glass | [docs/security/README.md](../security/README.md) |
| `docs/runbooks/` | Runbooks диагностики ошибок и отката | [docs/runbooks/README.md](../runbooks/README.md) |
| `docs/adr/` | Архитектурные решения (MADR ADR) | [docs/adr/README.md](../adr/README.md) |
| `scripts/` | Скрипты восстановления окружения и валидации | [scripts/README.md](../../scripts/README.md) |
| `.githooks/` | Версионируемые Git-хуки качества (К8, режим `100755`) | [.githooks/README.md](../../.githooks/README.md) |
| `.agents/` | Тонкий якорь правил и локальные физические навыки | [.agents/README.md](../../.agents/README.md) |
| `.github/` | GitHub Actions CI, шаблон PR, конфигурация Dependabot | [ci.yml](../../.github/workflows/ci.yml), [dependabot.yml](../../.github/dependabot.yml) |

## Границы зависимостей (Dependency Rules)

1. **`src/`** не имеет runtime-зависимостей от `vendor/` (только `php >= 8.1`, `ext-json`, `ext-mbstring`, `ext-curl`) и не зависит от `tests/`, `scripts/` или `.agents/`.
2. **Внутренние слои `src/`:**
   - `Contracts/`, `Enum/`, `Exception/` — базовые слои без зависимостей на `Http/` и `Resource/`.
   - `DTO/` — зависит только от `Enum/` (и соседних DTO), без HTTP-вызовов.
   - `Utils/` — чистые валидаторы и парсеры (`InputValidator`, `ContactValidator`, `KeyboardBuilder`, `WebhookHandler`), зависят от `DTO/`, `Enum/`, `Exception/`.
   - `Http/` — транспорт, `RetryHandler`, `RateLimiter`; зависит от `Contracts/`, `Exception/`, `Utils/`.
   - `Resource/` — конечные API-ресурсы; зависят от `Contracts/ClientInterface`, `DTO/`, `Enum/`, `Exception/`, `Utils/`.
   - `Client`, `ClientFactory`, `Config`, `ConfigBuilder`, `ResponseDecoder` — фасадный и конфигурационный слой композиции.
3. **`tests/`** зависит от `src/` и dev-зависимостей (`phpunit/phpunit`), но никогда не выполняет реальных сетевых запросов по умолчанию.
4. **`cfg/`** содержит только шаблоны (`*.example`); реальный `cfg/config.ini` строго в `.gitignore`.
5. **Запрещённые зоны:** родительский каталог вне корня Git-репозитория, `vendor/`, `build/`, `docs/refactoring/` и `.env` никогда не включаются в Git-индекс.
