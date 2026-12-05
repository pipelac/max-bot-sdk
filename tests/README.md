# Тесты (`tests/`)

Локальный контракт каталога автоматических тестов пространства имён `MaxBotSdk\Tests\` (PHPUnit 10.5).

## Разрешено

- `Helper/` — тестовые дублёры и утилиты (`MockHttpClient.php`), без реального сетевого ввода-вывода.
- `Unit/` — полностью изолированные offline unit-тесты, повторяющие структуру `src/` (`DTO/`, `Enum/`, `Http/`, `Resource/`).
- По явному opt-in в будущем: `Integration/` (только при заданных `MAX_TEST_BOT_TOKEN` / `MAX_TEST_CHAT_ID` с откатом в `finally`).

## Запрещено

- Реальные HTTP-вызовы к `platform-api2.max.ru` или внешним хостам в `tests/Unit/`.
- Использование продакшн-токенов (`MAX_BOT_TOKEN`) и реальных ПДн в фикстурах.
- Фиктивные тесты без assertions (`beStrictAboutTestsThatDoNotTestAnything="true"` в [phpunit.xml.dist](../phpunit.xml.dist)).

## Границы зависимостей

`tests/` зависит от `src/` и dev-зависимостей (`phpunit/phpunit`). Код в `src/` никогда не импортирует классы из `tests/`.

Каноническая карта структуры: [docs/guides/repository_structure.md](../docs/guides/repository_structure.md).
