#!/usr/bin/env python3
"""Verify that the repository follows the project authoring conventions.

The checks cover the rules that are easy to break by accident and expensive to
fix after the fact:

* every commit is authored and committed by the project owner;
* every commit subject follows the conventional ``<type>(<scope>): <description>``
  format;
* no tracked file mentions platform branding;
* no tracked file contains Chinese-language characters;
* no secret file is committed and the input directory stays ignored.

Usage
-----
    python scripts/check_repo_conventions.py
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

EXPECTED_NAME = "OumaCavin"
EXPECTED_EMAIL = "cavin.otieno012@gmail.com"

CONVENTIONAL = re.compile(
    r"^(feat|fix|docs|style|refactor|perf|test|build|ci|chore|revert)"
    r"(\([^)]*\))?!?: .+$"
)

# Branding that must never appear in a tracked file.
BRANDING_PATTERNS = [
    re.compile(r"minimax", re.IGNORECASE),
    re.compile(r"agent@minimax\.com", re.IGNORECASE),
    re.compile(r"Matrix Agent"),
    re.compile(r"window\.__matrix_errors__"),
    re.compile(r"MATRIX_ERROR_LOG"),
    re.compile(r"\[Matrix\]"),
]

# CJK ideographs, kana, hangul and full-width forms.
CJK = re.compile(r"[\u3000-\u9fff\uff00-\uffef\u3040-\u30ff\uac00-\ud7af]")

BINARY_SUFFIXES = {".png", ".jpg", ".jpeg", ".gif", ".pdf", ".svg", ".joblib", ".ico", ".webp"}
TEXT_SUFFIXES = {".py", ".md", ".toml", ".txt", ".yml", ".yaml", ".json", ".cfg", ".ini", ".ipynb"}

# This file holds the prohibited strings it searches for, so it is excluded
# from its own scan.
SCANNER_PATH = Path(__file__).resolve()

FORBIDDEN_TRACKED = {".env", ".env.local", ".env.production", "secrets.toml"}
REQUIRED_IGNORE = ["user_input_files/", ".env"]

failures: list[str] = []
notes: list[str] = []


def run(*args: str) -> str:
    """Run a git command and return its stdout."""
    return subprocess.run(
        ["git", *args], cwd=str(REPO_ROOT), capture_output=True, text=True, check=True
    ).stdout


def tracked_files() -> list[str]:
    """Return every tracked path."""
    return [line for line in run("ls-files").splitlines() if line]


def check_commits(baseline: str | None = None) -> None:
    """Verify commit authorship and subject formatting.

    When a baseline revision is supplied, only the commits added after that
    revision are inspected. That keeps the rule enforceable on new work
    without rewriting history that has already been pushed.
    """
    revision = ["--not", baseline] if baseline else []
    log = run("log", *revision, "--pretty=format:%an|%ae|%cn|%ce|%s")
    if not log.strip():
        notes.append("No commits found; commit checks were skipped.")
        return

    bad_identity = 0
    bad_format = 0
    total = 0
    for line in log.splitlines():
        parts = line.split("|", 4)
        if len(parts) != 5:
            continue
        total += 1
        author_name, author_email, committer_name, committer_email, subject = parts
        identity_ok = (
            author_name == EXPECTED_NAME
            and author_email == EXPECTED_EMAIL
            and committer_name == EXPECTED_NAME
            and committer_email == EXPECTED_EMAIL
        )
        if not identity_ok:
            bad_identity += 1
            failures.append(
                f"Commit '{subject[:60]}' is not authored by {EXPECTED_NAME} <{EXPECTED_EMAIL}>."
            )
        if not CONVENTIONAL.match(subject):
            bad_format += 1
            failures.append(
                f"Commit subject '{subject[:70]}' does not follow <type>(<scope>): <description>."
            )

    scope = f" after {baseline}" if baseline else ""
    notes.append(
        f"Checked {total} commits{scope}: {total - bad_identity} with correct "
        f"identity, {total - bad_format} with a conventional subject."
    )


def check_file_contents(files: list[str]) -> None:
    """Scan tracked text files for branding and non-English characters."""
    branding_hits = 0
    cjk_hits = 0
    for name in files:
        path = REPO_ROOT / name
        if path.suffix.lower() in BINARY_SUFFIXES:
            continue
        if path.resolve() == SCANNER_PATH:
            continue
        if path.suffix.lower() not in TEXT_SUFFIXES and name != ".gitignore":
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for pattern in BRANDING_PATTERNS:
            if pattern.search(text):
                branding_hits += 1
                failures.append(f"{name} contains prohibited branding text.")
                break
        if CJK.search(text):
            cjk_hits += 1
            failures.append(f"{name} contains Chinese-language characters.")

    notes.append(
        f"Scanned tracked text files: {branding_hits} branding hits, {cjk_hits} CJK hits."
    )


def check_secrets(files: list[str]) -> None:
    """Verify that no secret file is tracked."""
    for name in files:
        if Path(name).name in FORBIDDEN_TRACKED or Path(name).name.startswith(".env"):
            failures.append(f"{name} must not be committed.")

    ignore_path = REPO_ROOT / ".gitignore"
    ignore_text = ignore_path.read_text(encoding="utf-8") if ignore_path.exists() else ""
    for entry in REQUIRED_IGNORE:
        if entry not in ignore_text:
            failures.append(f".gitignore should list {entry}.")


def main() -> int:
    """Run every convention check and report the result."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--skip-commits",
        action="store_true",
        help="Skip the git history checks, useful on shallow clones.",
    )
    parser.add_argument(
        "--baseline",
        default=None,
        help="Only inspect the commits added after this revision.",
    )
    args = parser.parse_args()

    files = tracked_files()
    notes.append(f"Repository contains {len(files)} tracked files.")

    if not args.skip_commits:
        check_commits(args.baseline)
    check_file_contents(files)
    check_secrets(files)

    for note in notes:
        print(f"note: {note}")
    if failures:
        print()
        for failure in failures:
            print(f"FAIL: {failure}")
        print(f"\n{len(failures)} convention violation(s) found.")
        return 1

    print("\nAll repository conventions are satisfied.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
