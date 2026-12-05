# Стандарты тестирования и оценки качества (`docs/guides/testing_and_evals.md`)

Канонический стандарт тестирования `pipelac/max-bot-sdk` (К6).

## 1. Пирамида тестирования

| Уровень | Расположение / инструмент | Сеть | Когда запускается |
|---|---|---|---|
| **Static & Contract** | `composer validate --strict`, PHPStan L9 (`src/`), PHP-CS-Fixer (`@PER-CS2.0`), `scripts/validate-docs.py` | Нет | Pre-commit, pre-push, CI |
| **Unit (базовый слой)** | `tests/Unit/` (PHPUnit 10.5 + `tests/Helper/MockHttpClient.php`) | Запрещена | Локально, pre-push, CI (PHP 8.1 / 8.2 / 8.3) |
| **Contract & Schema** | Валидация `contracts/*.json` против JSON Schema и сверка `UpdateType` с `src/Enum/UpdateType.php` | Нет | Pre-commit, CI |
| **Sandbox Integration (opt-in)** | Будущий каталог `tests/Integration/` — только при заданных `MAX_TEST_BOT_TOKEN` и `MAX_TEST_CHAT_ID` | Да (только sandbox) | Ручной запуск / выделенный стенд, никогда в базовом CI |

## 2. Предупреждения как ошибки (Warnings-as-Errors)

- В `phpunit.xml.dist` включён `beStrictAboutTestsThatDoNotTestAnything="true"`; `composer test` запускает `phpunit --display-warnings`.
- **Целевой стандарт:** новые и изменённые тесты не должны вызывать PHP warnings, notices или deprecations (`phpunit --fail-on-warning --fail-on-deprecation --fail-on-notice`).
- **Зафиксированный baseline (PHP 8.5.12):** 338 тестов, 881 assertions, 5 deprecations `ReflectionMethod/Property::setAccessible()` в `tests/Unit/Http/CurlHttpClientTest.php:96,234,264,279,319`. Рост числа deprecations запрещён; устранение существующих 5 deprecations планируется отдельной задачей без смешивания с инфраструктурными изменениями.

## 3. Детерминизм (`Clock` и seed)

- Все тесты обязаны быть независимы от системных часов, часового пояса, локали и сети.
- При развитии компонентов со временем и задержками (`src/Http/RateLimiter.php`, `src/Http/RetryHandler.php`) следует инжектировать детерминированный `Clock` (например, PSR-20 `Psr\Clock\ClockInterface` или внутренний контракт) и фиксируемый генератор задержек, избегая реального `usleep()` в тестах.
- Для параметризованных и property-based тестов обязателен фиксированный seed (с выводом seed в лог при падении).

## 4. Пороги покрытия кода (Code Coverage)

- **Целевые пороги:**
  - Общее покрытие `src/`: **`>= 85%`**.
  - Критические модули безопасности и транспорта (`src/Config.php`, `src/Http/*`, `src/ResponseDecoder.php`, `src/Utils/WebhookHandler.php`, `src/Utils/InputValidator.php`): **`>= 95%`**.
- **Политика для существующего и нового кода:**
  - Зафиксировать фактическое покрытие по отчёту CI (`build/coverage.xml`, PHP 8.3 + Xdebug в [.github/workflows/ci.yml](../../.github/workflows/ci.yml)) и запретить его снижение.
  - Для любого нового или изменённого кода требовать покрытие **`>= 85%`** (и `>= 95%` в критических модулях).
  - Локально при отсутствии `xdebug` / `pcov` контроль покрытия делегируется CI.

## 5. Property-Based и Mutation-тестирование

- **Property-Based (стандарт для критических модулей):** при добавлении или существенном изменении парсеров и валидаторов (`InputValidator`, `ContactValidator`, `KeyboardBuilder`, `WebhookHandler`, `AbstractDto`) рекомендуется проверять инварианты на генеративных входах (UTF-8, граничные длины, malformed JSON) с фиксированным seed (например, `giorgiosironi/eris`).
- **Mutation-тестирование (стандарт):** для критических модулей целевой Mutation Score Indicator (MSI) **`>= 80%`** (инструмент `infection/infection` в выделенной проверке; не добавляется в `composer.json` без явного согласования тяжёлой dev-зависимости).

## 6. Применимость тестов К4/К5 и запрет фиктивных тестов

- **Тесты JSON-логов, RFC 9457 и OpenTelemetry (`InMemorySpanExporter`):** `[У] Неприменимо` — SDK является клиентской библиотекой без собственного HTTP-сервера и OTel-рантайма (см. [engineering_standards.md](engineering_standards.md)).
- **Запрет фиктивных тестов:** запрещены тесты ради цифры покрытия (вызов метода без проверки результата, `assertTrue(true)`, избыточное мокирование тестируемого класса). Каждый тест проверяет наблюдаемый контракт, возвращаемое значение или конкретный класс/код исключения.
- **Безопасный тестовый контур:** любые будущие live-мутации в `tests/Integration/` обязаны удалять созданные сообщения/комментарии/подписки в блоке `finally` и никогда не использовать `MAX_BOT_TOKEN`.
