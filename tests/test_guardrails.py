"""Repo-wide rules that must never break. If one of these fails, stop and tell josie."""

import json
import os
import re
from pathlib import Path

from scripts import pack_manifest

ROOT = Path(__file__).resolve().parents[1]
NOT_OURS = {"tools", "mock-api", "starter", "data", "tracks", "docs", "brand", ".venv", ".git"}
ANSWER_KEYS = "answer" + "-keys"  # built in two parts so this file doesn't match itself


def our_files(*suffixes):
    """Our own files: everything outside the pack's folders and tool caches."""
    for dirpath, dirnames, filenames in os.walk(ROOT):
        here = Path(dirpath)
        dirnames[:] = [
            d for d in dirnames if not (here == ROOT and d in NOT_OURS) and not d.endswith("cache")
        ]
        for name in filenames:
            path = here / name
            if path.suffix in suffixes:
                yield path.relative_to(ROOT), path.read_text(errors="replace")


def test_only_the_gateway_imports_anthropic():
    pattern = re.compile(r"^\s*(?:import anthropic|from anthropic\b)", re.MULTILINE)
    offenders = [str(rel) for rel, text in our_files(".py") if pattern.search(text)]
    assert offenders == ["gateway.py"], f"Call Claude only through gateway.ask(): {offenders}"


def test_no_code_or_prompt_mentions_the_scoring_keys():
    needles = (ANSWER_KEYS, ANSWER_KEYS.replace("-", "_"))
    offenders = [
        str(rel)
        for rel, text in our_files(".py", ".txt", ".json", ".toml", ".sh")
        # The deny rule and the pack's fingerprint list name the folders, and only that.
        if any(n in text for n in needles)
        and str(rel) not in {".claude/settings.json", "PACK_MANIFEST.txt"}
    ]
    assert offenders == [], f"Answer keys are for the pack's scorers only: {offenders}"


def test_claude_code_is_denied_the_scoring_keys_and_env():
    deny = json.loads((ROOT / ".claude" / "settings.json").read_text())["permissions"]["deny"]
    assert f"Read(**/{ANSWER_KEYS}/**)" in deny
    assert "Read(./.env)" in deny


def test_every_pack_file_is_as_it_arrived():
    assert pack_manifest.problems() == [], "The event pack is read-only. Undo the change."


def test_license_is_at_the_root():
    assert "MIT License" in (ROOT / "LICENSE").read_text()
