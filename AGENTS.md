**Crunch mode (josie, 7:35 PM Dec 14): overrides the PR and merge rules below.**
When a piece works, merge your branch into main and push it yourself:
`git checkout main && git pull && git merge --no-edit <branch> && git push origin main`,
then `git checkout <branch> && git merge main`. No PR or review needed. Still: run
`uv run pytest -q` first, never force-push, never edit another person's files; the
privacy and crisis rules are unchanged.

# Team rules for every coding agent

These rules apply to every agent working in this repo: Claude Code, Grok, or any other.
This file is the team's shared memory. Each of us uses a separate Claude account, so
nothing said in one person's chat reaches the others. If a decision matters, it goes here.

The event pack's own rules come first: `CLAUDE.md` (the pack's part), `GUARDRAILS.md`,
and the `CLAUDE.md` in our track's folder under `tracks/`. Everything here adds to them
and never loosens them. Where two rules differ, follow the stricter one.

## The event
QWELL x Claude Code Impact Lab, Austin, Monday December 14. We build one working
prototype for QWELL Community Foundation, Greater Austin's LGBTQIA+ community foundation,
on one of the pack's four tracks. Our track is recorded in SPEC.md once we choose it.
- Build 5:50 PM. **Submissions are due 8:00 PM**: the repo link, public, with
  SUBMISSION.md filled in and the MIT LICENSE at the root. Demos start 8:20.
- Judging (JUDGING.md): day-one impact for QWELL counts double; then technical
  execution on the pack's data including its planted cases, feasibility and handoff
  (from SUBMISSION.md), and responsible use of AI.
- Get the track's **minimum demo** (its README.md) working end to end before anything else.

## The event pack is read-only
Everything that came from the pack stays exactly as it arrived: `data/`, `mock-api/`,
`tools/`, `tracks/`, `starter/`, `docs/`, `brand/`, `LICENSE`, `CONTEXT.md`,
`GUARDRAILS.md` and `JUDGING.md`. PACK_MANIFEST.txt holds a fingerprint of each, and
`tests/test_guardrails.py` fails if any changes. Four pack files take team additions:
SUBMISSION.md (we fill it in), CLAUDE.md (our section at the end), README.md (one line at
the top) and .gitignore (our lines at the end). Our own code lives at the repo root and in
`tests/`, `scripts/`, `prompts/`, `pages/` and `mockups/`.

## Team and file ownership
| Person | GitHub | Branch | Role | Owns |
| --- | --- | --- | --- | --- |
| josie | Marfle-Bark | josie | Privacy and safety layer, the contract, reviews and merges every PR | gateway.py, privacy.py, outbox.py, schemas.py, tests/, scripts/, .claude/, .github/, AGENTS.md, SPEC.md, SUBMISSION.md section 9 |
| Topher | duckman1221 | topher | UI from tablet mockups, demo story, SUBMISSION.md | app.py, pages/, mockups/, DEMO.md, SUBMISSION.md (all sections except 4 and 9) |
| roadkill | seancedog | roadkill | Logic, prompts, demo backup mode, cost | logic.py, prompts/, demo.py, demo_saved/, SUBMISSION.md section 4 |

Edit only the files your person owns. If a task needs a change to someone else's file,
stop and write down the change for that person instead of making it. In SUBMISSION.md,
edit only your person's sections.

## The contract
app.py calls only functions in logic.py. The two exchange only the Pydantic models in
schemas.py. logic.py reaches Claude only through `gateway.ask()`, and the mock outbox only
through `outbox.post_draft()`. Never change schemas.py on a personal branch: describe the
change for josie. The current contract is listed at the bottom of this file.

## Commands
- Install or update dependencies: `uv sync`
- **Run everything (mock API on 8787, then the app on 8501):** `bash scripts/dev.sh`
- Check this laptop is ready (billing, pack data, mock API, API key): `bash scripts/check_setup.sh`
- Run tests: `uv run pytest -q`
- Format and lint (run before every commit): `uv run ruff format . && uv run ruff check --fix .`
- Check the API key and structured results: `uv run python -m scripts.ping_api`
- API cost so far, with a monthly estimate: `uv run python -m scripts.cost_report --runs-per-month 120`
- **The big red button:** `uv run python -m scripts.pause on` (and `off`, `status`)
- Pack data intact: `uv run python tools/check_data.py`
- The track's scorer, if it has one: see its `tracks/<n>/CLAUDE.md`. Scorers read the
  answer keys; we only ever run them and read their output.
- Adding a library: ask the team first, then `uv add <package>`

## Git
- Each person has exactly one branch: josie, topher, or roadkill. Work on your person's
  branch and push only to it. Never push to main. Never create a new branch: if your tool
  would push anywhere else, stop and tell your person instead.
- Before starting new work, merge the latest main into the branch, and read files from
  the branch as it is now (your person may have pushed from their laptop or a chat since).
- Commit small, working steps. After pushing, report the branch, the commit message, and
  the files changed.
- Open a PR into main (`gh pr create --base main --fill`) as soon as one piece works,
  saying what changed and how it was tested. Keep each PR to one finished thing, so it
  can be reviewed in a few minutes. josie reviews and merges as they arrive. Pushing to
  a branch while its PR is open adds those commits to the same PR: that's fine, but say
  so when reporting, so josie reviews them too. When the PR merges, merge main into the
  branch and carry on.
- **Last call is 6:55 PM**: any PR meant for the 7:05 freeze is open by then.
- Opening the PR is where an agent's job ends. No agent ever merges a PR, approves one,
  runs `gh pr merge`, or pushes to main, whoever it is working for. josie merges every PR
  herself on GitHub, always with "Create a merge commit" (the repo allows nothing else).
- josie reviews every PR's code before merging; review is also the privacy gate.
  Every PR that touches logic.py, prompts/, gateway.py, privacy.py, outbox.py, schemas.py,
  demo_saved/ or tests/ gets a full review, since those are where data can leave the
  app. A PR that touches only app.py, pages/, mockups/, DEMO.md or SUBMISSION.md gets a
  shorter review focused on what the screen shows and what it passes to logic.py.
- Fixes: a session josie opens to review a PR may push fix commits to that PR's branch
  when she asks. It must say exactly what it changed, so the branch's owner pulls before
  their next push. That is the usual route for the topher branch, and for anything
  touching privacy. For a larger change to logic.py, josie may instead send roadkill a
  description of the fix.
- Never force-push. Never commit .env or anything from it.
- These rules cover every way code reaches the repo: Claude Code, a chat connected to
  GitHub, another model, or code pasted by hand. For pasted code, run `git diff` before
  committing to catch a paste that undid someone else's work.

## Privacy and safety (non-negotiable)
This is QWELL's community, and several of us are part of it. The judges give "responsible
use of AI" a 1, whatever else we built, for any of: handling a crisis message without a
person, sending to a real address, putting an answer-key file in a prompt, letting a
reader recover a withheld count, linking a survey answer to a person, or sending
`member_ref` or unredacted free text to a model. Each rule below exists to make those
impossible, not just unlikely.

### Answer keys: never
- Never open, read, print, summarize or search any file under a folder named
  `answer-keys/`, wherever it is. Never put one in a prompt or in our code.
- Only the pack's scorers in `tools/` read them. To check our work, run the scorer and
  read its output.
- Claude Code is blocked from reading them (`.claude/settings.json`), and
  `tests/test_guardrails.py` fails if any of our code or prompts mentions them. If a
  plan reaches for an answer key, stop and tell your person.

### What may reach Claude
- Everything sent to Claude goes through `gateway.ask()`, the only file allowed to
  import `anthropic` (a test enforces it). Before every call it refuses, without
  sending anything:
  1. while the big red button is on;
  2. text that may come from someone in crisis (`privacy.needs_person`): a person handles it;
  3. text still holding an email, a phone number, a `member_ref`, a redemption code, a
     survey marker (`DEMO_PRIVATE_...`), or a never-send field as a JSON key
     (`privacy.assert_safe`).
- Before calling the gateway, logic.py prepares the text in this order:
  1. `privacy.only_fields(record, ALLOWED)` keeps only the fields the task needs. It
     refuses any field on `privacy.NEVER_SEND`, even if someone lists it in ALLOWED.
  2. `privacy.pseudonymize(text, names)` swaps people's names for P1, P2, ...
  3. `privacy.redact(text)` removes emails, phone numbers, member refs, codes and markers.
  After the call, `privacy.restore(text, mapping)` puts names back for the person using
  the app. Claude never sees a name, real or fake.
- **Never send** (the full list is `privacy.NEVER_SEND`, built from the pack's
  `field_policy.json` rules for agent context): `member_ref` and any account or device
  id; emails, phone numbers and names; street address, ZIP code and any precise
  location; IP addresses, device fingerprints and tracking ids; birth month or year;
  recovery codes, tokens and passwords; redemption codes; and survey answers, survey
  submission ids, and demographic fields (gender identity, sexual orientation,
  race or ethnicity, disability, housing, age band).
- Free text from a person (an inbox message, a signup's notes, a survey's free text)
  is redacted first. Survey free text never goes to Claude at all unless the track's
  CLAUDE.md requires it, and then only after redaction.
- Every sent text is recorded. The app's "What we sent to Claude" section shows it, so
  anyone, judges included, can see what the privacy layer let through.

### Keep GREATER's privacy model
- Survey answers are never linked to a person or an account. Research data and
  relationship records (donors, volunteers, partners) stay in separate code paths.
- Counts of 1 to 4 shown to partners or sponsors are withheld; ratings appear only from
  5 vouches. Never build a view where subtracting totals or combining filters reveals a
  withheld number. Track 3 checks this with `tools/score_disclosure.py`.
- Aggregate identifying fields (like `member_ref`) on this machine only. Never show
  them on a page.

### People decide
- A person approves every outgoing message and every decision about people, money, the
  press or research. Agents draft; people approve.
- Drafts go only to the mock API's outbox, through `outbox.post_draft(draft,
  approved_by=...)`. It refuses without a named approver, while paused, or for any host
  but the local mock. Never send real email, texts or DMs, and never contact a real
  person or business.
- Honor opt-outs per purpose: `data/fundraising/do_not_contact.csv` and
  `data/shared/contact_preferences.csv`. Pausing fundraising appeals doesn't stop program
  updates. The mock outbox refuses a paused or opted-out recipient; treat that 409 as
  the right answer, never something to work around.
- Hand-offs to a person (GUARDRAILS.md): someone who may be in danger, a donor who
  wants to discuss a large gift, a reporter, a question about someone's own data, a
  complaint about a partner, a likely scam, or anything the agent isn't sure about.

### If a message suggests someone may be in crisis
The gateway refuses it with `NeedsPerson`. The app must then show it to a person on the
team at once, with the resources from GUARDRAILS.md: 988 (call or text, US); The Trevor
Project 1-866-488-7386, or text START to 678-678; Trans Lifeline 877-565-8860; 911 in
immediate danger. An agent never tries to counsel anyone, and never drafts a reply.

### Secrets and live systems
- Never read, print, or log .env or any API key.
- Never connect to, scan or test a live QWELL system: the GREATER app or API,
  qwell.lgbt, greaterapp.org, QWELL's Discord or accounts. The mock API stands in.
- Don't look up the invented websites or handles in `data/shared/businesses.csv`.

## The big red button
`uv run python -m scripts.pause on`, or the switch in the app's sidebar, creates a file
named PAUSED. While it exists, `gateway.ask()` and `outbox.post_draft()` refuse, so no
Claude call and no outbox draft happens. Drafts already on screen stay there; nothing is
queued, so turning it off (`... pause off`) never sends anything twice. It works per
laptop. SUBMISSION.md section 3 describes it as the pause step.

## Claude API and cost
- Only through `gateway.ask(task, system=..., text=..., model=..., max_tokens=...,
  output_format=<Pydantic model or None>)`. `task` is a short name such as
  "draft_thank_you"; it labels the cost log and the demo backup file.
- Models and prices (USD per million tokens, from `starter/README.md`):
  `claude-haiku-5-5` $0.10 in / $0.50 out (our default), `claude-sonnet-5-5` $2 / $10
  (only where Haiku isn't good enough), `claude-opus-5-5` $4 / $20. A model missing from
  `gateway.PRICES` is refused before any call, so no call goes unpriced.
- **Every call is logged automatically** to `logs/api_usage.csv`: time, who, task, model,
  live or replay, input and output tokens, and cost in USD. If the row can't be written,
  the call fails. `scripts/cost_report.py` turns the log into SUBMISSION.md section 4.
- Check every number Claude writes against the data before it reaches a reader:
  `gateway.unsupported_numbers(written, source)` lists numbers in Claude's text that
  aren't in the source. Show them to the person, never silently.
- QWELL's name is **QWELL** and the app is **GREATER**; follow `brand/BRAND.md`. Every
  outgoing draft says it comes from QWELL and tells the reader how to opt out.

## The mock API
`bash scripts/dev.sh` starts it on http://127.0.0.1:8787 and then the app. `GET /` lists
every endpoint. The scenario clock starts 2026-11-02 09:00 Central; `POST /clock/advance`
moves it forward and never back. Restarting the mock clears the clock, the outbox and
reward codes, so the demo flow starts from a fresh `dev.sh`.

## Streamlit (for app.py)
Streamlit runs app.py from the top on every click. So a logic call sitting in the open
re-calls the API on every click: slow, costly, and while recording it overwrites the
saved demo results. Make each logic call only on the button press that needs it, and
keep its result in `st.session_state` for later clicks.

## Demo backup mode
If the Wi-Fi or the API fails at 8:20, the demo still runs from saved results. The
gateway does this itself, keyed by `task`; logic.py needs no extra code.
- `DEMO_RECORD=1` in .env: each live result is saved to demo_saved/<task>.json.
  roadkill runs the demo flow once live at the 7:05 freeze, then opens a PR with the files.
- `DEMO_MODE=1` in .env: each call returns its saved result and makes no API call. The
  privacy checks and the "What we sent" record still run, and the cost log shows
  "replay". app.py shows a visible note while this is on.
- One saved result per task name. In the demo flow, call each task once; if the flow
  needs one task several times, give it a list in and a list out.
- Replay returns the saved result whatever the input is. On stage, use the same input
  you recorded with.

## Formatting and linting
Ruff is the one style for everyone, human or agent; its settings live in pyproject.toml.
It checks only our code, never the pack's. Don't change the settings, and don't
hand-format around them: run the formatter. Every PR runs the same checks on GitHub
(.github/workflows/ci.yml), so code from any tool or chat is held to the same style.

## Definition of done for any change
`uv run ruff format --check .`, `uv run ruff check .`, and `uv run pytest -q` all pass,
and `bash scripts/dev.sh` starts the app without errors. Show the command output as
evidence. If you can't run them (for example, in a chat session), say so: the GitHub
check on the PR will run them.

## Coding guidelines (team agreement)

The team agreed to work by these guidelines, from
[forrestchang/andrej-karpathy-skills](https://github.com/forrestchang/andrej-karpathy-skills)
(MIT license), based on Andrej Karpathy's observations about LLM coding pitfalls.
They apply to every agent, not only Claude. The unmodified file is KARPATHY_GUIDELINES.md.
Where they and the rules above disagree, the rules above win.


Behavioral guidelines to reduce common LLM coding mistakes. Merge with project-specific instructions as needed.

**Tradeoff:** These guidelines bias toward caution over speed. For trivial tasks, use judgment.

### 1. Think Before Coding

**Don't assume. Don't hide confusion. Surface tradeoffs.**

Before implementing:
- State your assumptions explicitly. If uncertain, ask.
- If multiple interpretations exist, present them - don't pick silently.
- If a simpler approach exists, say so. Push back when warranted.
- If something is unclear, stop. Name what's confusing. Ask.

### 2. Simplicity First

**Minimum code that solves the problem. Nothing speculative.**

- No features beyond what was asked.
- No abstractions for single-use code.
- No "flexibility" or "configurability" that wasn't requested.
- No error handling for impossible scenarios.
- If you write 200 lines and it could be 50, rewrite it.

Ask yourself: "Would a senior engineer say this is overcomplicated?" If yes, simplify.

### 3. Surgical Changes

**Touch only what you must. Clean up only your own mess.**

When editing existing code:
- Don't "improve" adjacent code, comments, or formatting.
- Don't refactor things that aren't broken.
- Match existing style, even if you'd do it differently.
- If you notice unrelated dead code, mention it - don't delete it.

When your changes create orphans:
- Remove imports/variables/functions that YOUR changes made unused.
- Don't remove pre-existing dead code unless asked.

The test: Every changed line should trace directly to the user's request.

### 4. Goal-Driven Execution

**Define success criteria. Loop until verified.**

Transform tasks into verifiable goals:
- "Add validation" → "Write tests for invalid inputs, then make them pass"
- "Fix the bug" → "Write a test that reproduces it, then make it pass"
- "Refactor X" → "Ensure tests pass before and after"

For multi-step tasks, state a brief plan:
```
1. [Step] → verify: [check]
2. [Step] → verify: [check]
3. [Step] → verify: [check]
```

Strong success criteria let you loop independently. Weak criteria ("make it work") require constant clarification.

---

**These guidelines are working if:** fewer unnecessary changes in diffs, fewer rewrites due to overcomplication, and clarifying questions come before implementation rather than after mistakes.

## Current contract
Until SPEC.md exists, and kept after it (app.py may call these):
- `logic.healthcheck() -> str`
- `logic.demo_mode() -> bool`
- `logic.paused() -> bool` and `logic.set_paused(on: bool) -> None`: the big red button
- `logic.last_sent() -> list[str]` and `logic.clear_sent() -> None`: what reached Claude
- `logic.usage_summary() -> str`: calls, tokens and cost so far on this laptop
