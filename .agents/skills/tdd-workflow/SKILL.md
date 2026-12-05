---
name: tdd-workflow
description: Рабочий процесс TDD (Red-Green-Refactor) с PHPUnit 10.5 и PHPStan L9 для pipelac/max-bot-sdk.
---

# TDD Workflow (`pipelac/max-bot-sdk`)

Навык регламентирует разработку через тестирование для PHP SDK MAX Bot API.

## Цикл Red-Green-Refactor

1. **RED:** написать unit-тест в `tests/Unit/` до изменения кода и убедиться, что тест падает по ожидаемой причине.
2. **GREEN:** реализовать минимальный объём строго типизированного кода для прохождения теста.
3. **REFACTOR:** улучшить структуру и читаемость при зелёном наборе тестов, проверив PHPStan L9 и PHP-CS-Fixer.

## Правила тестирования SDK

- **Offline-first:** все unit-тесты используют `tests/Helper/MockHttpClient.php` и не обращаются к реальному API.
- **Строгие проверки:** `beStrictAboutTestsThatDoNotTestAnything="true"` в [phpunit.xml.dist](../../../phpunit.xml.dist); фиктивные тесты без осмысленных assertions запрещены.
- **Покрытие:** не снижать текущее покрытие; для нового и изменённого кода целевой порог `>= 85%`, для критических модулей безопасности/транспорта — `>= 95%`.
- **Параметризация:** использовать `@dataProvider` / атрибуты PHPUnit 10 для граничных случаев и ошибок валидации.

## Команды запуска

```bash
composer test
vendor/bin/phpunit --configuration phpunit.xml.dist tests/Unit/ConfigTest.php
composer analyse
```

## Источник истины

Общие правила и P0-инварианты: [AGENTS.md](../../../AGENTS.md).
