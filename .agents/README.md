# Каталог `.agents/` — локальные правила и навыки

Локальный контракт каталога агентной инфраструктуры `pipelac/max-bot-sdk`.

## Разрешено

- `rules/rules.md` — тонкий якорь на [AGENTS.md](../AGENTS.md) (`<= 24 000` байт UTF-8).
- `skills/<skill-name>/SKILL.md` — физические копии навыков, строго релевантных стеку PHP 8.1+ / Composer / MAX Bot SDK.
- `skills/skills-lock.json` — реестр навыков с источником, версией и точным `sha256` каждого `SKILL.md`.

## Запрещено

- Симлинки и junction-ссылки внутри `.agents/`.
- Вложенные каталоги `.git/` внутри `.agents/skills/`.
- Устаревший каталог `.agents/workflows/` (заменён навыками).
- Ссылки со схемой локальной ФС (`file:`-URI), абсолютные локальные пути и навыки от посторонних проектов (например, RSS / Symfony / SSH-серверы).

## Активные навыки

- [php-engineering](skills/php-engineering/SKILL.md) — стандарты PHP 8.1+, PER-CS 2.0, DTO, DI и безопасность SDK.
- [tdd-workflow](skills/tdd-workflow/SKILL.md) — цикл Red-Green-Refactor с PHPUnit 10.5 и PHPStan L9.
- [verification-loop](skills/verification-loop/SKILL.md) — протокол комплексной верификации перед коммитом и PR.
- [repo-scan](skills/repo-scan/SKILL.md) — разведка структуры, контрактов и зависимостей репозитория.
- Лок-файл целостности: [skills/skills-lock.json](skills/skills-lock.json).
