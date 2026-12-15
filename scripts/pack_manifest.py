"""Fingerprints of the event pack's files, so we notice if anything in it changes.

The pack (data, mock API, scorers, track briefs) is read-only for this team. scaffold
records a SHA-256 for each pack file in PACK_MANIFEST.txt, and tests/test_guardrails.py
fails if one changes or goes missing. The four pack files we add to are left out.

Run: uv run python -m scripts.pack_manifest check
"""

import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "PACK_MANIFEST.txt"
TEAM_EDITABLE = {"CLAUDE.md", "README.md", ".gitignore", "SUBMISSION.md"}


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(pack_commit: str, file_list: Path) -> int:
    names = sorted(n for n in file_list.read_text().splitlines() if n and n not in TEAM_EDITABLE)
    lines = [
        f"# Event pack greaterqwell/claudeimpactlabATX at {pack_commit}",
        "# Read-only for this team. Checked by tests/test_guardrails.py.",
    ]
    lines += [f"{digest(ROOT / name)}  {name}" for name in names]
    MANIFEST.write_text("\n".join(lines) + "\n")
    return len(names)


def problems() -> list[str]:
    found = []
    for line in MANIFEST.read_text().splitlines():
        if not line or line.startswith("#"):
            continue
        expected, name = line.split("  ", 1)
        path = ROOT / name
        if not path.exists():
            found.append(f"missing: {name}")
        elif digest(path) != expected:
            found.append(f"changed: {name}")
    return found


def main(argv: list[str]) -> int:
    if argv[:1] == ["write"] and len(argv) == 3:
        print(f"Recorded {write(argv[1], Path(argv[2]))} pack files in PACK_MANIFEST.txt.")
        return 0
    if argv[:1] == ["check"]:
        found = problems()
        print("\n".join(found) if found else "Every pack file is as it arrived.")
        return 1 if found else 0
    print("Usage: python -m scripts.pack_manifest check")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
