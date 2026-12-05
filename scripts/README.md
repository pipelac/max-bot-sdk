# Инженерные скрипты (`scripts/`)

Локальный контракт каталога кроссплатформенных скриптов автоматизации и локальной верификации.

## Разрешено

- Скрипты восстановления рабочего места: [restore-workspace.sh](restore-workspace.sh) (`100755`), [restore-workspace.ps1](restore-workspace.ps1).
- Кроссплатформенные валидаторы и гейты качества (К8): [validate-docs.py](validate-docs.py), [pre-commit-check.py](pre-commit-check.py), [commit-msg-check.py](commit-msg-check.py).
- Использование только стандартных библиотек ОС / Python 3 stdlib / установленных инструментов репозитория (`php`, `composer`, `git`).

## Запрещено

- Бизнес-логика SDK (место бизнес-логики — `src/`).
- Жёстко зашитые секреты, абсолютные локальные пути и интерактивные команды, зависающие в CI.
- Непроверяемый обход гейтов качества.

## Границы зависимостей

Скрипты не импортируются из `src/` и не входят в runtime-контракт Packagist-пакета.
Каноническая структура: [docs/guides/repository_structure.md](../docs/guides/repository_structure.md).
