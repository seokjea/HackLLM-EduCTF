"""Scan the working tree and Git history for high-confidence secret formats."""

from __future__ import annotations

import argparse
import re
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PATTERNS = {
    "OpenAI-style API key": re.compile(rb"\bsk-[A-Za-z0-9_-]{20,}\b"),
    "GitHub personal access token": re.compile(
        rb"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}\b"
    ),
    "GitHub fine-grained token": re.compile(rb"\bgithub_pat_[A-Za-z0-9_]{20,}\b"),
    "AWS access key": re.compile(rb"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b"),
    "PEM private key": re.compile(rb"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    "Supabase-style JWT": re.compile(
        rb"\beyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\b"
    ),
}
SKIP_PARTS = {".git", ".venv", "venv", "__pycache__"}


def findings(data: bytes) -> list[str]:
    return [name for name, pattern in PATTERNS.items() if pattern.search(data)]


def scan_working_tree() -> list[tuple[str, str]]:
    matches = []
    for path in ROOT.rglob("*"):
        if not path.is_file() or any(part in SKIP_PARTS for part in path.parts):
            continue
        try:
            data = path.read_bytes()
        except OSError:
            continue
        if b"\x00" in data[:4096]:
            continue
        for name in findings(data):
            matches.append((name, str(path.relative_to(ROOT))))
    return matches


def scan_history() -> list[str]:
    result = subprocess.run(
        ["git", "log", "-p", "--all", "--no-color"],
        cwd=ROOT,
        check=True,
        capture_output=True,
    )
    return findings(result.stdout)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--history",
        action="store_true",
        help="Also scan every Git diff in local history.",
    )
    args = parser.parse_args()

    matches = scan_working_tree()
    for name, path in matches:
        print(f"working-tree finding: {name} in {path}")

    history_matches = scan_history() if args.history else []
    for name in history_matches:
        print(f"history finding: {name}")

    if matches or history_matches:
        return 1
    print("No high-confidence secret formats found.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
