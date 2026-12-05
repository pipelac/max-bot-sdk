# Runbook: Откат релиза и Disaster Recovery (`docs/runbooks/rollback_and_dr.md`)

Регламент отката неисправной версии SDK и восстановления репозитория между зеркалами (К7).

## 1. Откат релиза Composer / Packagist (Patch-Forward)

В экосистеме Composer/Packagist **удаление опубликованных стабильных тегов нежелательно**, так как ломает `composer.lock` у потребителей. Каноническая стратегия — **patch-forward**:

1. **Немедленная фиксация на стороне потребителей:** закрепите в зависимых проектах предыдущую стабильную версию (`composer require pipelac/max-bot-sdk:2.4.0`).
2. **Подготовка revert-патча:**
   ```bash
   git checkout master
   git pull origin master
   git checkout -b fix/revert-broken-release
   git revert <commit-sha>
   ```
3. **Верификация:** прогоните полный цикл (`composer validate --strict`, `composer test`, `composer analyse`, `composer cs-check`, `python scripts/validate-docs.py`).
4. **Выпуск нового patch-тега:** обновите `CurlHttpClient::SDK_VERSION`, `CHANGELOG.md` и выпустите `vX.Y.(Z+1)` после одобрения `@pipelac` и зелёного CI.
5. **Критическая уязвимость в старом теге:** опубликуйте GitHub Security Advisory (автоматически попадёт в `composer audit` у всех потребителей).

## 2. Локальный откат незапушенной ветки

```bash
git status -sb
git log -n 10 --oneline
git checkout master
# Удаление временной ветки только после проверки, что нужные коммиты не потеряны:
git branch -d <branch-name>
```

## 3. Disaster Recovery (dual-remote: GitHub <-> `git.beirel.ru`)

Репозиторий поддерживает два удалённых хранилища:

- Основной: `https://github.com/pipelac/max-bot-sdk.git`
- Резервное зеркало: `https://git.beirel.ru/bzd/max-bot-sdk.git`

### Восстановление при недоступности одного из remotes

1. Клонируйте с доступного зеркала: `git clone --mirror <available-remote-url> max-bot-sdk-recovery.git`.
2. Проверьте целостность объектов: `git -C max-bot-sdk-recovery.git fsck --full`.
3. Сверьте последний тег и HEAD (`git tag -l --sort=-v:refname | head -n 5`, `git log -n 5 --oneline`).
4. После восстановления основного хоста и **явного подтверждения владельца (`@pipelac`)** синхронизируйте ветки и теги на восстановленный remote.
5. На чистой машине разработчика восстановите окружение скриптом `scripts/restore-workspace.sh` (или `.ps1`).
