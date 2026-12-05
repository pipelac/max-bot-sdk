#!/usr/bin/env python3
"""Кроссплатформенный валидатор Conventional Commits и трейлера Release-Note (К8)."""

from __future__ import annotations

import pathlib
import re
import sys

CONVENTIONAL_RX = re.compile(
    r"^(feat|fix|docs|style|refactor|perf|test|build|ci|chore|revert)"
    r"(\([a-z0-9._/-]+\))?"
    r"(!)?: .{3,}$"
)
RELEASE_NOTE_RX = re.compile(r"^Release-Note:\s+\S+", re.MULTILINE)


def validate_message(raw_message: str) -> list[str]:
    errors: list[str] = []
    lines = [ln for ln in raw_message.splitlines() if not ln.startswith("#")]
    if not lines:
        return ["Empty commit message."]

    header = lines[0].strip()
    if header.startswith(("Merge ", 'Revert "', "fixup! ", "squash! ")):
        return []

    match = CONVENTIONAL_RX.match(header)
    if not match:
        errors.append(
            "Commit header must follow Conventional Commits: "
            "<type>(<scope>): <description> (types: feat|fix|docs|style|refactor|perf|test|build|ci|chore|revert)."
        )
        return errors

    commit_type = match.group(1)
    is_breaking = bool(match.group(3)) or ("BREAKING CHANGE:" in raw_message)

    if len(header) > 100:
        errors.append(f"Commit header too long ({len(header)} > 100 chars).")

    if commit_type in ("feat", "fix") or is_breaking:
        if not RELEASE_NOTE_RX.search(raw_message):
            errors.append(
                "User-facing commit (feat/fix/breaking) requires trailer 'Release-Note: <summary>' "
                "(or 'Release-Note: none')."
            )

    return errors


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        sys.stderr.write("[FAIL] Usage: commit-msg-check.py <commit-msg-file> | --text <message>\n")
        return 2

    if argv[1] == "--text":
        msg = argv[2] if len(argv) > 2 else ""
    else:
        msg = pathlib.Path(argv[1]).read_text(encoding="utf-8")

    errors = validate_message(msg)
    if errors:
        for err in errors:
            sys.stderr.write(f"[FAIL] commit-msg: {err}\n")
        return 1

    sys.stdout.write("[OK] commit-msg policy passed.\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
