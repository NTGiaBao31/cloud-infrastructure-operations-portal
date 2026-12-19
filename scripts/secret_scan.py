"""Fail when a tracked file contains a credential pattern. Does not print the secret."""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PATTERNS = (
    ("private-key", re.compile(r"-----BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY-----")),
    ("aws-access-key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("github-token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b")),
    ("slack-token", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b")),
    ("assigned-secret", re.compile(r"(?i)(?:api[_-]?key|client[_-]?secret|password)\s*=\s*['\"][^'\"]{12,}['\"]")),
)
SKIP_PARTS = {".venv", "graphify-out", "instance", "__pycache__", ".git"}


def tracked_files():
    completed = subprocess.run(
        ["git", "ls-files", "-z"],
        cwd=ROOT,
        capture_output=True,
        check=False,
    )
    if completed.returncode == 0 and completed.stdout:
        for name in completed.stdout.decode("utf-8", errors="replace").split("\0"):
            if name:
                yield ROOT / name
        return
    for path in ROOT.rglob("*"):
        if path.is_file() and not any(part in SKIP_PARTS for part in path.parts):
            yield path


def main():
    findings = []
    for path in tracked_files():
        if any(part in SKIP_PARTS for part in path.parts):
            continue
        if path.suffix.lower() in {".png", ".jpg", ".jpeg", ".gif", ".webp", ".db", ".pyc"}:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        relative = path.relative_to(ROOT).as_posix()
        for name, pattern in PATTERNS:
            for match in pattern.finditer(text):
                line = text.count("\n", 0, match.start()) + 1
                findings.append(f"{relative}:{line}: {name}")
    if findings:
        print(f"Secret scan found {len(findings)} match(es). Values are not printed.")
        print("\n".join(findings))
        return 1
    print("Secret scan: no credential patterns in tracked files.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
