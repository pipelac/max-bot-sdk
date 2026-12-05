# Исходный код SDK (`src/`)

Локальный контракт каталога исходного кода пространства имён `MaxBotSdk\` (PSR-4).

## Разрешено

- Только строго типизированный PHP 8.1+ (`declare(strict_types=1);`), соответствующий `@PER-CS2.0` и PHPStan level 9.
- Слои:
  - `Contracts/` — узкие интерфейсы зависимостей (DIP/ISP).
  - `DTO/` — `final` иммутабельные DTO (`private __construct`, `fromArray()`, `toArray()`).
  - `Enum/` — backed enums домена MAX Bot API.
  - `Exception/` — `MaxException` и `final` leaf-исключения.
  - `Http/` — `CurlHttpClient`, `RetryHandler`, `RateLimiter`.
  - `Resource/` — конечные API-ресурсы, наследующие `ResourceAbstract`.
  - `Utils/` — чистые валидаторы, построители и `WebhookHandler`.
  - Корень `src/` — фасад `Client`, `ClientFactory`, `Config`, `ConfigBuilder`, `ResponseDecoder`.

## Запрещено

- Прямой отладочный вывод (`var_dump`, `print_r`, `echo`, `print`, `dd`, `die`, `exit`) и пустые блоки `catch (...) {}`.
- Сторонние runtime-зависимости Composer (только `php >= 8.1`, `ext-json`, `ext-mbstring`, `ext-curl`).
- Жёстко зашитые секреты, токены, ПДн и отключение TLS по умолчанию.
- Обратные зависимости от `tests/`, `scripts/`, `docs/` или `.agents/`.

## Канонический стандарт

Полные границы слоёв: [docs/guides/repository_structure.md](../docs/guides/repository_structure.md).
Правила проекта: [AGENTS.md](../AGENTS.md).
