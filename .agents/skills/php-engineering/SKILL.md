---
name: php-engineering
description: Стандарты разработки PHP 8.1+ для pipelac/max-bot-sdk: strict types, PER-CS 2.0, иммутабельные DTO, чистый DI, PHPStan L9 и безопасность SDK.
---

# PHP Engineering (`pipelac/max-bot-sdk`)

Навык задаёт инженерные стандарты PHP 8.1+ для клиентского SDK MAX Bot API.

## Базовые стандарты

- **Строгая типизация:** каждый PHP-файл начинается с `declare(strict_types=1);`, все параметры, свойства и возвращаемые типы типизированы.
- **Возможности PHP 8.1+:** constructor property promotion, `readonly` свойства, backed enums (`src/Enum/`), `match`.
- **Код-стайл:** `@PER-CS2.0` (конфигурация в [.php-cs-fixer.dist.php](../../../.php-cs-fixer.dist.php)), короткий синтаксис массивов `[]`, отсортированные `use`-импорты.
- **Иммутабельность и `final`:** все leaf-классы, исключения и DTO помечены `final`; `Config` и DTO не имеют сеттеров (паттерн `private __construct` + `fromArray()` + `toArray()`).

## Архитектура и безопасность

- **Точка входа:** фасад `MaxBotSdk\Client` с ленивой инициализацией ресурсов и чистым DI через интерфейсы в `src/Contracts/`.
- **Обработка ошибок:** выбрасывать специализированные исключения иерархии `MaxException` (никогда не подменять ошибку фиктивными значениями).
- **Секреты и TLS:** не логировать открытый токен (`InputValidator::maskToken()`), оставлять `verify_ssl = true`, сравнивать webhook-секрет через `hash_equals()`.
- **Минимальные зависимости:** ноль сторонних runtime-зависимостей в `composer.json` (только `ext-json`, `ext-mbstring`, `ext-curl`).

## Контроль качества

```bash
composer validate --strict
composer analyse
composer cs-check
composer test
```

## Источник истины

Конституция и P0-инварианты проекта: [AGENTS.md](../../../AGENTS.md).
