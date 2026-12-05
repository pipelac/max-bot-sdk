# Журнал архитектурных решений (ADR)

Каталог неизменяемых архитектурных решений `pipelac/max-bot-sdk` в формате **MADR** (Markdown Any Decision Records).

## Правила каталога

- **Разрешено:** нумерованные файлы `NNNN-short-kebab-title.md` со статусом (`Proposed`, `Accepted`, `Deprecated`, `Superseded by ADR-XXXX`).
- **Запрещено:** перезаписывать историю принятых ADR задним числом; при пересмотре решения создаётся новый ADR со ссылкой `Superseded by`.
- **Границы:** ADR фиксируют *почему* принято решение (рассмотренные альтернативы и последствия), а актуальные правила всегда живут в [AGENTS.md](../../AGENTS.md) и [docs/guides/](../guides/README.md).

## Реестр ADR

| ID | Название | Статус | Дата |
|---|---|---|---|
| [ADR-0001](0001-enterprise-foundation.md) | Внедрение инженерного фундамента Tier-1 Enterprise для PHP SDK | Accepted | 2026-12-06 |
