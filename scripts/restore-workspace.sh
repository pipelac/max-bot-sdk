#!/usr/bin/env sh
# Восстанавливает рабочее окружение репозитория pipelac/max-bot-sdk после git clone (К9).
set -eu

REPO_ROOT="$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)"
cd "$REPO_ROOT"

SKIP_INSTALL=0
for arg in "$@"; do
  case "$arg" in
    --skip-install) SKIP_INSTALL=1 ;;
  esac
done

printf '[INFO] Restoring workspace in: %s\n' "$REPO_ROOT"

# 1. Настройка Git hooks
git config core.hooksPath .githooks
HOOKS_PATH="$(git config --get core.hooksPath)"
printf '[OK] git core.hooksPath = %s\n' "$HOOKS_PATH"

# 2. Проверка toolchain
if ! command -v php >/dev/null 2>&1; then
  printf '[FAIL] PHP >= 8.1 is required but php was not found in PATH.\n' >&2
  exit 1
fi

if ! php -r 'exit(version_compare(PHP_VERSION, "8.1.0", ">=") ? 0 : 1);' 2>/dev/null; then
  PHP_VER="$(php -r 'echo PHP_VERSION;' 2>/dev/null || true)"
  printf '[FAIL] PHP >= 8.1 is required (found: %s).\n' "$PHP_VER" >&2
  exit 1
fi

if ! php -r 'foreach (["json","mbstring","curl"] as $e) { if (!extension_loaded($e)) { exit(1); } }' 2>/dev/null; then
  printf '[FAIL] Missing required PHP extensions: json, mbstring, curl.\n' >&2
  exit 1
fi

PHP_VER="$(php -r 'echo PHP_VERSION;' 2>/dev/null)"
printf '[OK] PHP %s (extensions: json, mbstring, curl)\n' "$PHP_VER"

if [ -f ".php-version" ]; then
  printf '[INFO] Baseline PHP target (.php-version): %s\n' "$(cat .php-version)"
fi

if ! command -v composer >/dev/null 2>&1; then
  printf '[FAIL] Composer is required but not found in PATH.\n' >&2
  exit 1
fi
printf '[OK] Composer found\n'

PYTHON_BIN=""
for candidate in python3 python; do
  if command -v "$candidate" >/dev/null 2>&1; then
    if "$candidate" -c 'import sys; raise SystemExit(0 if sys.version_info >= (3, 8) else 1)' >/dev/null 2>&1; then
      PYTHON_BIN="$candidate"
      break
    fi
  fi
done

if [ -z "$PYTHON_BIN" ]; then
  printf '[FAIL] Python 3.8+ is required for validate-docs and pre-commit checks.\n' >&2
  exit 1
fi
printf '[OK] Python found (%s)\n' "$PYTHON_BIN"

# 3. Создание .env из .env.example без секретов (до composer install)
if [ ! -f ".env" ] && [ -f ".env.example" ]; then
  cp .env.example .env
  printf '[OK] Created .env from .env.example (fill MAX_BOT_TOKEN locally; never commit)\n'
else
  printf '[OK] .env already exists (preserved)\n'
fi

if ! git check-ignore -q .env; then
  printf '[FAIL] .env is NOT ignored by .gitignore (P0 violation)\n' >&2
  exit 1
fi
printf '[OK] .env is ignored by Git\n'

# 4. Установка зависимостей Composer
if [ "$SKIP_INSTALL" -eq 0 ]; then
  printf '[INFO] Installing Composer dependencies...\n'
  if ! composer install --no-interaction --prefer-dist --no-progress; then
    printf '[FAIL] composer install failed (check network or Composer auth.json / GITHUB_TOKEN, or re-run with --skip-install)\n' >&2
    exit 1
  fi
  printf '[OK] Composer dependencies installed\n'
else
  printf '[WARN] Skipping composer install (--skip-install)\n'
fi

# 5. Smoke-валидация
composer validate --strict --no-interaction
printf '[OK] composer validate --strict\n'

if [ -f "scripts/validate-docs.py" ]; then
  "$PYTHON_BIN" scripts/validate-docs.py
  printf '[OK] validate-docs.py\n'
fi

if [ -f "vendor/bin/phpunit" ]; then
  php vendor/bin/phpunit --configuration phpunit.xml.dist --do-not-cache-result
  printf '[OK] PHPUnit smoke suite passed\n'
fi

printf '[OK] Workspace restore completed successfully.\n'
