#!/usr/bin/env bash
# Is this laptop ready? Billing goes where it should, the pack is intact, the mock API
# runs, and the key in .env works. Run from the repo root: bash scripts/check_setup.sh
set -u
cd "$(dirname "$0")/.."
problems=0
pass() { printf '  ok   %s\n' "$1"; }
fail() { printf '  FIX  %s\n' "$1"; problems=$((problems + 1)); }

echo "Billing (Claude Code on your Pro plan, the app on the event's Organization)"
if [ -n "${ANTHROPIC_API_KEY:-}" ]; then
  fail "ANTHROPIC_API_KEY is set in this terminal. Claude Code started here can bill the
       Organization instead of your Pro plan. Remove the export (check ~/.zshrc and
       ~/.bash_profile), open a new Terminal window, and run this again."
else
  pass "No API key in this terminal's environment"
fi
for var in ANTHROPIC_AUTH_TOKEN ANTHROPIC_BASE_URL CLAUDE_CODE_USE_BEDROCK CLAUDE_CODE_USE_VERTEX; do
  [ -n "${!var:-}" ] && fail "$var is set in this terminal: unset it before starting claude."
done
if grep -qs '^ANTHROPIC_API_KEY=.' .env; then
  pass ".env has a key (read by the app only)"
else
  fail "No key in .env: cp .env.example .env, then paste your Organization key"
fi

echo "Event pack"
if [ "${SKIP_PACK_TOOLS:-0}" = "1" ]; then
  echo "  skip pack tools (SKIP_PACK_TOOLS=1)"
else
  uv run python tools/check_data.py >/dev/null 2>&1 && pass "Pack data intact" \
    || fail "tools/check_data.py failed: run it to see why"
  uv run python tools/smoke_test_api.py >/dev/null 2>&1 && pass "Mock API answers every endpoint" \
    || fail "tools/smoke_test_api.py failed: run it to see why"
fi
uv run python -m scripts.pack_manifest check >/dev/null && pass "No pack file changed" \
  || fail "A pack file changed: uv run python -m scripts.pack_manifest check"

echo "Claude API (two tiny calls, logged with their cost)"
if [ "${SKIP_API:-0}" = "1" ]; then
  echo "  skip API (SKIP_API=1)"
elif out="$(uv run python -m scripts.ping_api 2>&1)" && grep -q "Structured results work" <<<"$out"; then
  pass "Key works, and structured results work"
else
  fail "API check failed:"; printf '%s\n' "$out" | sed 's/^/       /'
fi

echo
if [ "$problems" -eq 0 ]; then echo "All set."; else echo "$problems thing(s) to fix above."; fi
echo "Last step, in Claude Code: run /status and check it shows your Claude account, not an API key."
exit "$problems"
