# Инженерные руководства (`docs/guides/`)

Локальный контракт каталога инженерных стандартов и регламентов `pipelac/max-bot-sdk`.

## Разрешено

- Канонические инженерные стандарты репозитория (структура, документация, тестирование, SRE/инженерия, управление релизами).

## Запрещено

- Пользовательские учебники MAX Bot API (их место — `docs/01..08-*.md`).
- Хронология решений (использовать [docs/adr/](../adr/README.md)) и операционные процедуры реагирования (использовать `docs/runbooks/`).
- Вымышленные спецификации несуществующих сервисов.

## Содержание каталога

- [repository_structure.md](repository_structure.md) — каноническая структура репозитория и границы зависимостей.
- [documentation_standards.md](documentation_standards.md) — Living Docs Governance, Diátaxis и гигиена Markdown.
- [testing_and_evals.md](testing_and_evals.md) — стандарты тестирования, покрытие, детерминизм, property/mutation-тесты (К6).
- [engineering_standards.md](engineering_standards.md) — SRE-стандарты, таймауты, retry и контракт наблюдаемости К5 (К7).
- [release_management.md](release_management.md) — SemVer, CycloneDX SBOM, политика лицензий и supply chain (К7).
