#!/usr/bin/env python3
"""Кроссплатформенный валидатор документации, правил агента, навыков и контрактов (К1-К4, К8)."""

from __future__ import annotations

import hashlib
import json
import os
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent

MAX_RULE_BYTES = 24_000
MAX_THIN_ANCHOR_BYTES = 3_000

REQUIRED_READMES = [
    "README.md",
    "src/README.md",
    "tests/README.md",
    "cfg/README.md",
    "contracts/README.md",
    "docs/README.md",
    "docs/guides/README.md",
    "docs/architecture/README.md",
    "docs/security/README.md",
    "docs/runbooks/README.md",
    "docs/adr/README.md",
    "scripts/README.md",
    ".agents/README.md",
    ".githooks/README.md",
]

EXCLUDED_DIRS = {".git", "vendor", "build", "node_modules"}
LOCAL_PATH_RX = re.compile(r"(?:[A-Za-z]:\\Users\\|/Users/[A-Za-z0-9._-]+/|/home/[A-Za-z0-9._-]+/)")
LINK_RX = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
ERROR_CODE_RX = re.compile(r"^MAXSDK-[A-Z0-9]+-[0-9]{3}$")
RUNBOOK_PATH_RX = re.compile(r"^docs/runbooks/[a-z0-9_-]+\.md(#[-a-z0-9_]+)?$")


def is_excluded(path: pathlib.Path) -> bool:
    parts = path.relative_to(ROOT).parts
    if any(p in EXCLUDED_DIRS for p in parts):
        return True
    if len(parts) >= 2 and parts[0] == "docs" and parts[1] == "refactoring":
        return True
    return False


def check_rule_budgets(errors: list[str]) -> list[tuple[str, int]]:
    budgets: list[tuple[str, int]] = []
    rule_files: list[pathlib.Path] = []
    for candidate in [ROOT / "AGENTS.md", ROOT / "GEMINI.md"]:
        if candidate.is_file():
            rule_files.append(candidate)
        else:
            errors.append(f"[RULES] Missing required rule file: {candidate.relative_to(ROOT).as_posix()}")

    for nested in sorted(ROOT.rglob("AGENTS.md")):
        if not is_excluded(nested) and nested not in rule_files:
            rule_files.append(nested)

    rules_dir = ROOT / ".agents" / "rules"
    if rules_dir.is_dir():
        for rf in sorted(rules_dir.glob("*.md")):
            if rf not in rule_files:
                rule_files.append(rf)
    else:
        errors.append("[RULES] Missing directory: .agents/rules/")

    for rf in rule_files:
        rel = rf.relative_to(ROOT).as_posix()
        size = rf.stat().st_size
        budgets.append((rel, size))
        if size > MAX_RULE_BYTES:
            errors.append(f"[RULES] Byte budget exceeded for {rel}: {size} > {MAX_RULE_BYTES}")

    for anchor in ["GEMINI.md", ".agents/rules/rules.md"]:
        ap = ROOT / anchor
        if ap.is_file():
            sz = ap.stat().st_size
            txt = ap.read_text(encoding="utf-8")
            if "AGENTS.md" not in txt:
                errors.append(f"[RULES] Thin anchor {anchor} must reference AGENTS.md")
            if sz > MAX_THIN_ANCHOR_BYTES:
                errors.append(f"[RULES] Thin anchor {anchor} too large ({sz} > {MAX_THIN_ANCHOR_BYTES} B)")

    return budgets


def check_skills(errors: list[str]) -> int:
    agents_dir = ROOT / ".agents"
    if not agents_dir.is_dir():
        errors.append("[SKILLS] Missing .agents/ directory")
        return 0

    if (agents_dir / "workflows").exists():
        errors.append("[SKILLS] Deprecated .agents/workflows/ directory is forbidden")

    for dirpath, dirnames, filenames in os.walk(agents_dir, followlinks=False):
        dp = pathlib.Path(dirpath)
        for d in list(dirnames):
            full = dp / d
            if full.is_symlink():
                errors.append(f"[SKILLS] Symlink directory forbidden: {full.relative_to(ROOT).as_posix()}")
            if d == ".git":
                errors.append(f"[SKILLS] Nested .git forbidden: {full.relative_to(ROOT).as_posix()}")
        for fn in filenames:
            full = dp / fn
            if full.is_symlink():
                errors.append(f"[SKILLS] Symlink file forbidden: {full.relative_to(ROOT).as_posix()}")
            if fn == ".git":
                errors.append(f"[SKILLS] Nested .git file forbidden: {full.relative_to(ROOT).as_posix()}")

    lock_path = agents_dir / "skills" / "skills-lock.json"
    if not lock_path.is_file():
        errors.append("[SKILLS] Missing .agents/skills/skills-lock.json")
        return 0

    try:
        lock = json.loads(lock_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        errors.append(f"[SKILLS] Invalid JSON in skills-lock.json: {exc}")
        return 0

    locked_paths: set[str] = set()
    skills_list = lock.get("skills", [])
    if not isinstance(skills_list, list) or not skills_list:
        errors.append("[SKILLS] skills-lock.json must contain non-empty 'skills' list")
        return 0

    for item in skills_list:
        rel_path = item.get("path", "")
        expected_hash = item.get("sha256", "")
        target = ROOT / rel_path
        locked_paths.add(rel_path)
        if not target.is_file():
            errors.append(f"[SKILLS] Locked skill missing on disk: {rel_path}")
            continue
        actual_hash = hashlib.sha256(target.read_bytes()).hexdigest()
        if actual_hash != expected_hash:
            errors.append(f"[SKILLS] SHA-256 mismatch for {rel_path}: expected {expected_hash}, got {actual_hash}")

    for disk_skill in sorted((agents_dir / "skills").rglob("SKILL.md")):
        rel = disk_skill.relative_to(ROOT).as_posix()
        if rel not in locked_paths:
            errors.append(f"[SKILLS] Unregistered skill not in skills-lock.json: {rel}")

    return len(locked_paths)


def check_markdown_and_links(errors: list[str]) -> int:
    for req in REQUIRED_READMES:
        if not (ROOT / req).is_file():
            errors.append(f"[STRUCTURE] Missing required local contract README: {req}")

    md_files = sorted(p for p in ROOT.rglob("*.md") if not is_excluded(p))
    adj: dict[str, set[str]] = {}

    for p in md_files:
        rel = p.relative_to(ROOT).as_posix()
        raw = p.read_bytes()
        if raw.startswith(b"\xef\xbb\xbf"):
            errors.append(f"[HYGIENE] UTF-8 BOM found in {rel}")
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError as exc:
            errors.append(f"[HYGIENE] Non-UTF-8 file {rel}: {exc}")
            continue
        if "\r\n" in text:
            errors.append(f"[HYGIENE] CRLF line endings found in {rel}")

        in_fence = False
        h1_count = 0
        neighbors: set[str] = set()

        for line_no, line in enumerate(text.splitlines(), 1):
            if re.match(r"^\s*```", line):
                in_fence = not in_fence
                continue
            if LOCAL_PATH_RX.search(line):
                errors.append(f"[HYGIENE] Absolute local path in {rel}:{line_no}")
            if (rel.startswith("docs/") or rel.startswith(".agents/")) and "file://" in line:
                errors.append(f"[HYGIENE] Forbidden file:// reference in {rel}:{line_no}")
            if "](file://" in line:
                errors.append(f"[HYGIENE] Forbidden markdown file:// link in {rel}:{line_no}")
            if in_fence:
                continue
            if re.match(r"^#\s+", line):
                h1_count += 1

            for match in LINK_RX.finditer(line):
                target_raw = match.group(1).strip()
                if re.match(r"^(https?://|mailto:|#)", target_raw):
                    continue
                path_part = target_raw.split("#", 1)[0]
                if not path_part:
                    continue
                resolved = (p.parent / path_part).resolve()
                try:
                    target_rel = resolved.relative_to(ROOT).as_posix()
                except ValueError:
                    errors.append(f"[LINKS] Link escapes repository root in {rel}:{line_no} -> {target_raw}")
                    continue
                if not resolved.exists():
                    errors.append(f"[LINKS] Broken link in {rel}:{line_no} -> {target_raw}")
                else:
                    neighbors.add(target_rel)

        if h1_count != 1:
            errors.append(f"[HYGIENE] Expected exactly 1 '# H1' heading in {rel}, found {h1_count}")

        adj[rel] = neighbors

    # BFS reachability from entrypoints (README.md, AGENTS.md) to detect orphans in docs/
    visited: set[str] = set()
    queue: list[str] = [s for s in ("README.md", "AGENTS.md") if s in adj]
    while queue:
        cur = queue.pop(0)
        if cur in visited:
            continue
        visited.add(cur)
        for nxt in adj.get(cur, ()):
            if nxt not in visited:
                queue.append(nxt)

    for p in md_files:
        rel = p.relative_to(ROOT).as_posix()
        if rel.startswith("docs/") and rel not in visited:
            errors.append(f"[ORPHAN] Unreachable doc in docs/: {rel}")

    return len(md_files)


def check_contracts(errors: list[str]) -> int:
    contracts_dir = ROOT / "contracts"
    if not contracts_dir.is_dir():
        errors.append("[CONTRACTS] Missing contracts/ directory")
        return 0

    required_json = [
        "error_codes.json",
        "error_codes.schema.json",
        "config.schema.json",
        "webhook_update.schema.json",
    ]
    parsed: dict[str, dict] = {}
    for name in required_json:
        jp = contracts_dir / name
        if not jp.is_file():
            errors.append(f"[CONTRACTS] Missing contract file: contracts/{name}")
            continue
        raw = jp.read_bytes()
        if raw.startswith(b"\xef\xbb\xbf"):
            errors.append(f"[CONTRACTS] UTF-8 BOM in contracts/{name}")
        text = raw.decode("utf-8")
        if "\r\n" in text:
            errors.append(f"[CONTRACTS] CRLF in contracts/{name}")
        try:
            data = json.loads(text)
            if not isinstance(data, dict):
                errors.append(f"[CONTRACTS] Root must be JSON object in contracts/{name}")
            else:
                parsed[name] = data
        except json.JSONDecodeError as exc:
            errors.append(f"[CONTRACTS] Invalid JSON in contracts/{name}: {exc}")

    reg = parsed.get("error_codes.json")
    error_count = 0
    if reg is not None:
        if reg.get("prefix") != "MAXSDK":
            errors.append(f"[CONTRACTS] Unexpected error prefix: {reg.get('prefix')!r}")
        items = reg.get("errors")
        if not isinstance(items, list) or not items:
            errors.append("[CONTRACTS] error_codes.json must have non-empty 'errors' array")
        else:
            seen_codes: set[str] = set()
            valid_subsystems = {"CFG", "HTTP", "API", "VAL", "FILE", "WH"}
            valid_severities = {"info", "warning", "error", "critical"}
            for idx, entry in enumerate(items):
                code = entry.get("code", "")
                if not isinstance(code, str) or not ERROR_CODE_RX.match(code):
                    errors.append(f"[CONTRACTS] Invalid error code at index {idx}: {code!r}")
                elif code in seen_codes:
                    errors.append(f"[CONTRACTS] Duplicate error code: {code}")
                else:
                    seen_codes.add(code)

                if entry.get("subsystem") not in valid_subsystems:
                    errors.append(f"[CONTRACTS] Invalid subsystem for {code}: {entry.get('subsystem')!r}")
                severity = entry.get("severity")
                if severity not in valid_severities:
                    errors.append(f"[CONTRACTS] Invalid severity for {code}: {severity!r}")
                hint = entry.get("remediation_hint", "")
                if not isinstance(hint, str) or len(hint.strip()) < 10:
                    errors.append(f"[CONTRACTS] Short or missing remediation_hint for {code}")

                runbook = entry.get("runbook")
                if severity in ("error", "critical"):
                    if not isinstance(runbook, str) or not RUNBOOK_PATH_RX.match(runbook):
                        errors.append(f"[CONTRACTS] Missing or invalid runbook path for {code}: {runbook!r}")
                    else:
                        rb_file = ROOT / runbook.split("#", 1)[0]
                        if not rb_file.is_file():
                            errors.append(f"[CONTRACTS] Referenced runbook does not exist for {code}: {runbook}")
                elif runbook is not None:
                    rb_file = ROOT / str(runbook).split("#", 1)[0]
                    if not rb_file.is_file():
                        errors.append(f"[CONTRACTS] Referenced runbook does not exist for {code}: {runbook}")
            error_count = len(seen_codes)

    # Cross-check webhook_update.schema.json enum vs src/Enum/UpdateType.php
    wh_schema = parsed.get("webhook_update.schema.json")
    update_enum_php = ROOT / "src" / "Enum" / "UpdateType.php"
    if wh_schema is not None and update_enum_php.is_file():
        php_cases = sorted(re.findall(r"case\s+\w+\s*=\s*'([^']+)';", update_enum_php.read_text(encoding="utf-8")))
        schema_cases = sorted(wh_schema.get("properties", {}).get("update_type", {}).get("enum", []))
        if php_cases != schema_cases:
            errors.append(f"[CONTRACTS] webhook_update.schema.json enum drifted from src/Enum/UpdateType.php")

    # Cross-check config.schema.json bounds vs src/Config.php
    cfg_schema = parsed.get("config.schema.json")
    cfg_php = ROOT / "src" / "Config.php"
    if cfg_schema is not None and cfg_php.is_file():
        cfg_text = cfg_php.read_text(encoding="utf-8")
        props = cfg_schema.get("properties", {})
        checks = [
            ("MIN_TIMEOUT", props.get("timeout", {}).get("minimum")),
            ("MAX_TIMEOUT", props.get("timeout", {}).get("maximum")),
            ("MAX_RETRIES", props.get("retries", {}).get("maximum")),
            ("MAX_RATE_LIMIT", props.get("rate_limit", {}).get("maximum")),
        ]
        for const_name, schema_val in checks:
            m = re.search(rf"public const {const_name}\s*=\s*(\d+);", cfg_text)
            if m and int(m.group(1)) != schema_val:
                errors.append(f"[CONTRACTS] config.schema.json mismatch with Config::{const_name} ({schema_val} != {m.group(1)})")

    return error_count


def check_gitignore(errors: list[str]) -> None:
    gi = ROOT / ".gitignore"
    if not gi.is_file():
        errors.append("[HYGIENE] Missing .gitignore")
        return
    raw = gi.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        errors.append("[HYGIENE] UTF-8 BOM in .gitignore")
    try:
        lines = {ln.strip() for ln in raw.decode("utf-8").splitlines() if ln.strip() and not ln.strip().startswith("#")}
    except UnicodeDecodeError as exc:
        errors.append(f"[HYGIENE] .gitignore is not valid UTF-8: {exc}")
        return
    for required in (".env", "/cfg/config.ini"):
        if required not in lines:
            errors.append(f"[HYGIENE] .gitignore must exclude '{required}'")


def main() -> int:
    errors: list[str] = []
    budgets = check_rule_budgets(errors)
    skill_count = check_skills(errors)
    md_count = check_markdown_and_links(errors)
    code_count = check_contracts(errors)
    check_gitignore(errors)

    for rel, size in budgets:
        sys.stdout.write(f"[BUDGET] {rel}: {size} / {MAX_RULE_BYTES} bytes\n")

    if errors:
        for err in errors:
            sys.stderr.write(f"[FAIL] {err}\n")
        sys.stderr.write(f"[FAIL] validate-docs failed with {len(errors)} error(s).\n")
        return 1

    sys.stdout.write(
        f"[OK] validate-docs passed: {md_count} markdown files, {skill_count} locked skills, "
        f"{code_count} unique error codes, 0 errors.\n"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
