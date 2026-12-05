---
name: repo-scan
description: Быстрая разведка структуры, контрактов, зависимостей и границ модулей в pipelac/max-bot-sdk.
---

# Repo Scan (`pipelac/max-bot-sdk`)

Навык для безопасной read-only разведки репозитория перед проектированием изменений или аудитом.

## Порядок разведки

1. **Состояние Git:** `git status -sb`, `git branch -a`, `git remote -v`, `git log -n 10 --oneline`.
2. **Манифесты и гейты:** проверить [composer.json](../../../composer.json), [phpstan.neon](../../../phpstan.neon), [phpunit.xml.dist](../../../phpunit.xml.dist), [.php-cs-fixer.dist.php](../../../.php-cs-fixer.dist.php), [.github/workflows/ci.yml](../../../.github/workflows/ci.yml).
3. **Точки входа и контракты:** изучить `src/Contracts/`, `src/Client.php`, `src/ClientFactory.php`, `src/Config.php`, `src/Exception/`.
4. **Документация:** сверить [AGENTS.md](../../../AGENTS.md), [README.md](../../../README.md) и [CHANGELOG.md](../../../CHANGELOG.md) с реальным кодом (при расхождении верить коду).

## Ограничения безопасности

- Не сканировать каталоги за пределами корня Git-репозитория.
- Не читать `.env`, `cfg/config.ini` и файлы приватных ключей.
