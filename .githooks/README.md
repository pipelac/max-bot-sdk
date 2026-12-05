# Git Hooks (`.githooks/`)

Локальный контракт каталога версионируемых Git-хуков `pipelac/max-bot-sdk` (К8).

## Активация

Хуки активируются автоматически скриптом восстановления окружения ([scripts/restore-workspace.sh](../scripts/restore-workspace.sh) или [scripts/restore-workspace.ps1](../scripts/restore-workspace.ps1)) либо вручную:

```bash
git config core.hooksPath .githooks
```

## Активные хуки (режим `100755`, LF)

| Хук | Назначение | Дублирование в CI |
|---|---|---|
| `pre-commit` | Быстрая проверка staged-файлов (`<= 60 с`): запрещённые файлы, секреты, антипаттерны, PHP lint/style/types, JSON, `validate-docs` | Джобы `docs-and-contracts`, `code-style`, `phpstan`, `security-and-sbom` |
| `commit-msg` | Conventional Commits + трейлер `Release-Note:` для `feat`/`fix`/breaking | Джоб `commit-policy` |
| `pre-push` | Полный локальный прогон: `composer validate`, PHPUnit, PHPStan, CS-Fixer, `validate-docs`, `pre-commit-check --all` | Все джобы [.github/workflows/ci.yml](../.github/workflows/ci.yml) |

## Запрещено

- Использовать `--no-verify` для обхода блокирующих проверок.
- Хранить в хуках тяжёлую бизнес-логику (только тонкий вызов кроссплатформенных скриптов из [scripts/](../scripts/README.md)).
