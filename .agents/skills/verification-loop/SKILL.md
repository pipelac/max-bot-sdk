---
name: verification-loop
description: Комплексная верификация сборки, типов, стиля, тестов, документации и безопасности перед коммитом или PR.
---

# Verification Loop (`pipelac/max-bot-sdk`)

Последовательный протокол проверки качества перед завершением задачи и публикацией PR.

## Фазы верификации

1. **Манифест:** `composer validate --strict`
2. **Статический анализ (L9):** `composer analyse`
3. **Код-стайл (PER-CS 2.0):** `composer cs-check`
4. **Unit-тесты (PHPUnit 10.5):** `composer test`
5. **Документация, контракты и правила:** `python scripts/validate-docs.py` (или `python3`)
6. **Pre-commit проверки:** `python scripts/pre-commit-check.py --staged`
7. **Аудит зависимостей (CI / при доступе к Packagist):** `composer audit --no-interaction`
8. **Проверка диффа:** `git status -sb` и `git diff --stat` (проверить отсутствие секретов и лишних изменений)

## Формат отчёта

```text
VERIFICATION REPORT
===================
Manifest:   [PASS/FAIL]
Types:      [PASS/FAIL] (PHPStan L9)
Style:      [PASS/FAIL] (PER-CS 2.0)
Tests:      [PASS/FAIL] (passed/total)
Docs/Rules: [PASS/FAIL] (validate-docs)
Security:   [PASS/FAIL] (secrets / audit)
Diff:       [N files changed]
```

## Источник истины

Конституция проекта: [AGENTS.md](../../../AGENTS.md).
