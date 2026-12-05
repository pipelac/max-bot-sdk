# Contributing to Max Bot SDK

Спасибо за интерес к проекту! Ниже описан процесс внесения изменений.

## Требования к окружению

- **PHP** 8.1+
- **Extensions:** `json`, `mbstring`, `curl`
- **Composer** для управления зависимостями

## Установка

```bash
git clone https://github.com/pipelac/max-bot-sdk.git
cd max-bot-sdk
# Автоматическое восстановление окружения (hooks, зависимости, .env, smoke-check):
# Linux / macOS:
./scripts/restore-workspace.sh
# Windows (PowerShell 5.1+):
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/restore-workspace.ps1
```

Скрипты восстановления: [scripts/restore-workspace.sh](scripts/restore-workspace.sh), [scripts/restore-workspace.ps1](scripts/restore-workspace.ps1). Шаблон переменных окружения — [.env.example](.env.example).

## Формат коммитов и релизные заметки

Репозиторий использует **Conventional Commits** (`<type>(<scope>): <description>`).
Для пользовательских изменений (`feat`, `fix` и breaking-коммитов с `!`) обязателен трейлер:

```text
Release-Note: Краткое описание изменения для CHANGELOG
```

Если изменение не влияет на пользователей, укажите `Release-Note: none`.

## Безопасность

Об уязвимостях сообщайте приватно согласно [SECURITY.md](SECURITY.md). Никогда не коммитьте `.env`, `cfg/config.ini`, ключи и реальные токены.

## Код-стайл

Проект следует **PER-CS 2.0** с синтаксисом `[]` (short array syntax).

```bash
# Проверка стиля
vendor/bin/php-cs-fixer fix --config=.php-cs-fixer.dist.php --dry-run --diff

# Автоматическое исправление
vendor/bin/php-cs-fixer fix --config=.php-cs-fixer.dist.php
```

## Тестирование

```bash
# Запуск всех тестов
vendor/bin/phpunit --configuration phpunit.xml.dist

# С покрытием (требуется Xdebug)
vendor/bin/phpunit --configuration phpunit.xml.dist --coverage-html build/coverage
```

## Статический анализ

```bash
vendor/bin/phpstan analyse --configuration phpstan.neon
```

## Pull Request Checklist

- [ ] Все тесты проходят (`vendor/bin/phpunit`)
- [ ] PHPStan не выдаёт ошибок
- [ ] Код-стайл проверен (`php-cs-fixer --dry-run`)
- [ ] PHPDoc обновлён для новых/изменённых публичных методов
- [ ] Новые классы помечены `final` (если не предназначены для наследования)
- [ ] Новые leaf-exceptions наследуют `MaxException`
- [ ] DTO следуют паттерну: `private __construct` + `fromArray()` + `toArray()`

## Архитектурные принципы

Подробный список требований: [docs/REQUIREMENTS.md](docs/REQUIREMENTS.md)

- **Immutability** — Config и DTO без setters
- **DI** — зависимости через конструктор
- **Final by default** — все leaf-классы `final`
- **PER-CS 2.0** — единый стиль кода
- **PHP 8.1+** — typed properties, readonly, enums, match, constructor promotion
