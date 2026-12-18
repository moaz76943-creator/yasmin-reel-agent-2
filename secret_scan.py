#!/usr/bin/env python3
"""Fail-closed secret scanner. Run before every commit/push.

Usage: python3 secret_scan.py [paths...]   (default: whole repo tree)
Exit 0 = clean, 1 = findings, 2 = usage error.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("private-key", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |PGP )?PRIVATE KEY-----")),
    ("aws-access-key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("github-token", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{30,}\b")),
    ("github-pat", re.compile(r"\bgithub_pat_[A-Za-z0-9_]{30,}\b")),
    ("openai-key", re.compile(r"\bsk-(?:proj-)?[A-Za-z0-9_-]{20,}\b")),
    ("google-api-key", re.compile(r"\bAIza[0-9A-Za-z_-]{30,}\b")),
    ("slack-token", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b")),
    ("telegram-bot-token", re.compile(r"\b\d{8,10}:[A-Za-z0-9_-]{35}\b")),
    ("jwt", re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b")),
    ("bearer", re.compile(r"(?i)\bauthorization\s*:\s*bearer\s+[A-Za-z0-9._-]{16,}")),
    ("assigned-secret", re.compile(
        r"(?i)\b(?:api[_-]?key|access[_-]?token|auth[_-]?token|password|passwd|"
        r"client[_-]?secret|private[_-]?key)\b\s*[:=]\s*['\"][^'\"]{8,}['\"]")),
    ("email", re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")),
]
SKIP_DIRS = {".git", "__pycache__", "node_modules", ".venv", "venv", "output", "models"}
SKIP_SUFFIXES = {".mp4", ".wav", ".mp3", ".png", ".jpg", ".jpeg", ".onnx", ".gguf",
                 ".safetensors", ".pyc", ".woff", ".woff2", ".ttf", ".otf"}
ALLOWLIST_FILES = {".env.example"}  # placeholder names with empty values only
# Addresses that are documentation placeholders, not personal data.
ALLOWLIST_EMAIL_DOMAINS = {"example.com", "example.org", "example.net"}


def scan_text(text: str, rel: str) -> list[str]:
    findings = []
    for name, pattern in PATTERNS:
        for match in pattern.finditer(text):
            if name == "email" and match.group(0).rsplit("@", 1)[-1].lower() in ALLOWLIST_EMAIL_DOMAINS:
                continue
            line = text.count("\n", 0, match.start()) + 1
            findings.append(f"{rel}:{line}: {name}")
    return findings


def iter_files(root: Path):
    if root.is_file():
        yield root
        return
    for path in sorted(root.rglob("*")):
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if path.is_file() and path.suffix.lower() not in SKIP_SUFFIXES:
            yield path


def main(argv: list[str]) -> int:
    roots = [Path(a) for a in argv] or [Path(__file__).resolve().parent]
    findings: list[str] = []
    scanned = 0
    for root in roots:
        if not root.exists():
            print(f"missing path: {root}", file=sys.stderr)
            return 2
        for path in iter_files(root):
            if path.name == Path(__file__).name:
                continue  # pattern definitions themselves
            try:
                text = path.read_text(encoding="utf-8")
            except (UnicodeDecodeError, OSError):
                findings.append(f"{path}: unreadable-or-non-utf8")
                continue
            scanned += 1
            if path.name in ALLOWLIST_FILES:
                for line in text.splitlines():
                    if "=" in line and not line.strip().startswith("#"):
                        value = line.split("=", 1)[1].strip()
                        if value:
                            findings.append(f"{path}: non-empty value in placeholder file")
                continue
            findings.extend(scan_text(text, str(path)))
    if findings:
        print("SECRET SCAN FAILED:")
        print("\n".join(findings))
        return 1
    print(f"secret_scan: clean ({scanned} files)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
