## What this changes

## How it was tested

## Checklist
- [ ] Only files my role owns (see AGENTS.md); no pack file changed
- [ ] Every Claude call goes through `gateway.ask()`; text prepared with only_fields, pseudonymize, redact
- [ ] Nothing under `answer-keys/` read, referenced or put in a prompt
- [ ] Drafts go only to the mock outbox, after a person approves
- [ ] `uv run ruff format --check .`, `uv run ruff check .` and `uv run pytest -q` pass
- [ ] `bash scripts/dev.sh` starts without errors
- [ ] No real personal data, no keys, no .env
