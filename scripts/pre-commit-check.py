#!/usr/bin/env python3
"""Кроссплатформенная обёртка pre-commit проверок (К8): секреты, антипаттерны, PHP, JSON, docs."""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import shutil
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent

FORBIDDEN_FILENAMES = {
    ".env",
    ".env.local",
    "cfg/config.ini",
}
FORBIDDEN_SUFFIXES = (".pem", ".key", "_rsa", "_ed25519")

SECRET_ALLOWLIST_PATHS = {
    ".env.example",
    "cfg/config.ini.example",
    "scripts/pre-commit-check.py",
}

SECRET_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("Private key block", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA |PGP )?PRIVATE KEY-----")),
    ("AWS Access Key ID", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("GitHub Classic Token", re.compile(r"\bghp_[A-Za-z0-9]{36}\b")),
    ("GitHub Fine-Grained Token", re.compile(r"\bgithub_pat_[A-Za-z0-9_]{22,}\b")),
    ("Slack Token", re.compile(r"\bxox[baprs]-[0-9A-Za-z-]{10,}\b")),
    ("Hardcoded MAX_BOT_TOKEN", re.compile(r"MAX_BOT_TOKEN\s*[:=]\s*['\"]?(?!REPLACE_|YOUR_|\$\{|<)[A-Za-z0-9._:-]{20,}['\"]?")),
    (
        "Hardcoded secret assignment",
        re.compile(
            r"(?i)\b(?:api_key|secret_key|bot_token|access_token|private_token)\s*[:=]\s*['\"](?!REPLACE_|YOUR_|test_|dummy_|example_|fake_)[A-Za-z0-9/+._:-]{20,}['\"]"
        ),
    ),
]

PHP_SRC_ANTIPATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("PHP debug/output call in src/", re.compile(r"\b(?:var_dump|print_r|dd|die|exit|eval)\s*\(")),
    ("PHP echo/print in src/", re.compile(r"(?:^|[;\s{}])(?:echo\s+|print\s*\(|print\s+['\"$])")),
    ("JS console.log artifact", re.compile(r"\bconsole\.log\s*\(")),
    ("Empty catch block", re.compile(r"catch\s*\([^)]+\)\s*\{\s*\}")),
]

JS_TS_ANTIPATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("console.log call", re.compile(r"\bconsole\.log\s*\(")),
    ("TypeScript any annotation", re.compile(r":\s*any\b")),
    ("TypeScript @ts-ignore", re.compile(r"@ts-ignore\b")),
]

PY_ANTIPATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("Raw Python print call (use sys.stdout.write or logger)", re.compile(r"(?<!\.)\b" + r"print\s*\(")),
    ("Bare/silent except pass", re.compile(r"except(?:\s+Exception)?\s*:\s*" + r"pass\b")),
]


def run_cmd(cmd: list[str], cwd: pathlib.Path = ROOT) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True, encoding="utf-8", errors="replace")


def list_files(mode: str) -> list[str]:
    if mode == "staged":
        res = run_cmd(["git", "diff", "--cached", "--name-only", "--diff-filter=ACMR"])
    else:
        res = run_cmd(["git", "ls-files"])
    if res.returncode != 0:
        raise RuntimeError(f"git file listing failed: {res.stderr.strip()}")
    return [ln.strip().replace("\\", "/") for ln in res.stdout.splitlines() if ln.strip()]


def check_forbidden_files(files: list[str], errors: list[str]) -> None:
    for rel in files:
        if rel in FORBIDDEN_FILENAMES or rel.startswith(".env.") and rel != ".env.example":
            errors.append(f"[FORBIDDEN] Sensitive file must never be committed: {rel}")
        if rel.endswith(FORBIDDEN_SUFFIXES):
            errors.append(f"[FORBIDDEN] Key material file must never be committed: {rel}")


def check_secrets(files: list[str], mode: str, errors: list[str]) -> None:
    if shutil.which("gitleaks"):
        cmd = (
            ["gitleaks", "protect", "--staged", "--no-banner", "--redact"]
            if mode == "staged"
            else ["gitleaks", "detect", "--no-git", "--no-banner", "--redact"]
        )
        res = run_cmd(cmd)
        if res.returncode != 0:
            errors.append(f"[SECRETS] gitleaks detected potential secret:\n{res.stdout}{res.stderr}")

    for rel in files:
        if rel in SECRET_ALLOWLIST_PATHS:
            continue
        p = ROOT / rel
        if not p.is_file():
            continue
        raw = p.read_bytes()
        if b"\x00" in raw:
            continue
        text = raw.decode("utf-8", errors="replace")
        for idx, line in enumerate(text.splitlines(), 1):
            for label, rx in SECRET_PATTERNS:
                if rx.search(line):
                    errors.append(f"[SECRETS] {label} matched in {rel}:{idx}")


def check_antipatterns(files: list[str], errors: list[str]) -> None:
    for rel in files:
        p = ROOT / rel
        if not p.is_file():
            continue
        raw = p.read_bytes()
        if b"\x00" in raw:
            continue
        text = raw.decode("utf-8", errors="replace")

        if rel.startswith("src/") and rel.endswith(".php"):
            # Strip block comments for clean multi-line empty-catch check
            if re.search(r"catch\s*\([^)]+\)\s*\{\s*\}", text):
                errors.append(f"[ANTIPATTERN] Empty catch block in {rel}")
            for idx, line in enumerate(text.splitlines(), 1):
                stripped = line.lstrip()
                if stripped.startswith(("//", "*", "/*")):
                    continue
                for label, rx in PHP_SRC_ANTIPATTERNS:
                    if label == "Empty catch block":
                        continue
                    if rx.search(line):
                        errors.append(f"[ANTIPATTERN] {label} in {rel}:{idx}")

        elif rel.endswith((".js", ".ts", ".jsx", ".tsx")):
            for idx, line in enumerate(text.splitlines(), 1):
                stripped = line.lstrip()
                if stripped.startswith(("//", "*", "/*")):
                    continue
                for label, rx in JS_TS_ANTIPATTERNS:
                    if rx.search(line):
                        errors.append(f"[ANTIPATTERN] {label} in {rel}:{idx}")

        elif rel.endswith(".py"):
            for idx, line in enumerate(text.splitlines(), 1):
                stripped = line.lstrip()
                if stripped.startswith("#") or "# noqa: T201" in line:
                    continue
                for label, rx in PY_ANTIPATTERNS:
                    if rx.search(line):
                        errors.append(f"[ANTIPATTERN] {label} in {rel}:{idx}")


def check_json_files(files: list[str], errors: list[str]) -> None:
    for rel in files:
        if not rel.endswith(".json"):
            continue
        p = ROOT / rel
        if not p.is_file():
            continue
        try:
            json.loads(p.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError) as exc:
            errors.append(f"[JSON] Invalid JSON in {rel}: {exc}")


def check_php_tools(files: list[str], errors: list[str]) -> None:
    php_files = [f for f in files if f.endswith(".php") and (ROOT / f).is_file()]
    if not php_files:
        return

    php_bin = shutil.which("php")
    if not php_bin:
        errors.append("[PHP] 'php' executable not found in PATH")
        return

    for rel in php_files:
        res = run_cmd([php_bin, "-l", rel])
        if res.returncode != 0:
            errors.append(f"[PHP-LINT] Syntax error in {rel}: {res.stdout.strip()} {res.stderr.strip()}")

    cs_fixer = ROOT / "vendor" / "bin" / "php-cs-fixer"
    if cs_fixer.is_file():
        cmd = [
            php_bin,
            str(cs_fixer),
            "fix",
            "--config=.php-cs-fixer.dist.php",
            "--dry-run",
            "--diff",
            "--allow-risky=yes",
            "--using-cache=no",
            "--",
            *php_files,
        ]
        res = run_cmd(cmd)
        if res.returncode != 0:
            errors.append(f"[CS-FIXER] Style violations:\n{res.stdout}")

    src_php = [f for f in php_files if f.startswith("src/")]
    phpstan = ROOT / "vendor" / "bin" / "phpstan"
    if src_php and phpstan.is_file():
        res = run_cmd([php_bin, str(phpstan), "analyse", "--configuration", "phpstan.neon", "--no-progress"])
        if res.returncode != 0:
            errors.append(f"[PHPSTAN] Static analysis failed:\n{res.stdout}")


def run_validate_docs(errors: list[str]) -> None:
    validator = ROOT / "scripts" / "validate-docs.py"
    if not validator.is_file():
        return
    res = run_cmd([sys.executable, str(validator)])
    if res.returncode != 0:
        errors.append(f"[DOCS] validate-docs.py failed:\n{res.stdout}{res.stderr}")


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Pre-commit quality gate for pipelac/max-bot-sdk")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--staged", action="store_true", help="Check only git staged files (default)")
    group.add_argument("--all", action="store_true", help="Check all tracked files")
    parser.add_argument("--no-php-tools", action="store_true", help="Skip php-cs-fixer/phpstan/php -l")
    args = parser.parse_args(argv[1:])

    mode = "all" if args.all else "staged"
    files = list_files(mode)
    errors: list[str] = []

    check_forbidden_files(files, errors)
    check_secrets(files, mode, errors)
    check_antipatterns(files, errors)
    check_json_files(files, errors)
    if not args.no_php_tools:
        check_php_tools(files, errors)
    run_validate_docs(errors)

    if errors:
        for err in errors:
            sys.stderr.write(f"[FAIL] {err}\n")
        sys.stderr.write(f"[FAIL] pre-commit-check ({mode}) blocked with {len(errors)} error(s).\n")
        return 1

    sys.stdout.write(f"[OK] pre-commit-check ({mode}) passed ({len(files)} file(s) inspected).\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
