# Безопасность (`docs/security/`)

Локальный контракт каталога документов AppSec, моделирования угроз и управления доступом `pipelac/max-bot-sdk` (К7).

## Разрешено

- [rbac_and_access.md](rbac_and_access.md) — матрица RBAC репозитория, Packagist, CI и принципа наименьших привилегий для ботов MAX.
- [stride_threat_model.md](stride_threat_model.md) — модель угроз STRIDE по компонентам SDK.
- [secrets_and_break_glass.md](secrets_and_break_glass.md) — ротация секретов без простоя и протокол Break-Glass.

## Запрещено

- Хранить реальные токены, приватные ключи, учётные данные, IP-адреса внутренних серверов и эксплуатабельные 0-day PoC до патча.
- Дублировать SLA приёма уязвимостей (канонический владелец — [SECURITY.md](../../SECURITY.md)).
