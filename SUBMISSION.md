# Submission

Everything built at the Impact Lab is open source (MIT) and donated to QWELL. All demo data is synthetic (the pack's fictional records and the casebook's invented cases). No API keys, real names or real contact details are in this file or the repo.

## 1. Team and track

- Team name: Marfle-Bark (branches josie, topher, roadkill)
- Team members: josie (casebook, human judgement, SPEC.md, `schemas.py`), Chris / topher (story: DEMO.md, SUBMISSION.md, mockups), Reuben / roadkill (logic, gift demo screen, cost, showcase)
- Track: Modern Organization Operations (Track 1)
- How far we got: the track's **minimum demo** runs end to end in `demo.py`: paste a gift notice, check an editable row beside its source, approve, get one thank-you draft to edit, download a CSV, and a repeated notice is held as a duplicate. From the full brief, the **logic** for reading a volunteer's own words into a profile, matching a first task, and handing off to a person is in `logic.py` with a casebook in `prompts/casebook.md` (see `SPEC.md`). It does **not** have a screen yet. The coordinator queue and volunteer detail views are **mockups** in `mockups/coordinator/`, not working software. The welcome follow-up, per-purpose contact preferences and the Executive Director digest screen are next steps.
- The QWELL user named in the brief: QWELL's General Operations Lead, in the role of a volunteer coordinator, working with Executive Director Clayton Gibson.

**Summary.** Nobody at QWELL owns volunteer placement full-time, so people who offer to help can wait, and gifts are recorded and thanked by hand. We built a small tool the volunteer coordinator can use on a laptop. A gift notice becomes a checked row on the laptop (no Claude call), a duplicate is held instead of thanked twice, and Claude drafts one thank-you in QWELL's voice for a person to edit and approve. The same architecture reads a volunteer's own words and suggests a first task that fits their time and skills, with a person approving every message. What changes for the coordinator: less typing, no double thank-yous, and a clear list of what needs a person. The big idea: **humans give the weights through examples, not rules**. A casebook of real quoted cases carries judgement better than brittle rules.

**Architecture, in four parts.**
1. **Laptop boundary.** Raw notices and volunteer details stay on the laptop. Parsing and duplicate checks are code (`logic.parse_gift`, `logic.record_gift`) with no Claude call. Names become placeholders like P1 (`privacy.pseudonymize`) before anything leaves.
2. **Gateway.** `gateway.ask()` is the only path to Claude. It logs what was sent (`logs/api_usage.csv`, and "What we sent to Claude" on screen), blocks crisis text (`privacy.CRISIS`, `NeedsPerson`), tracks cost per call, and has the pause button.
3. **Judgement.** Short prompts (`prompts/`) plus a casebook of real cases quoted exactly from the pack, with what was right to do and what we learned from failures. Examples, not brittle rules. Every prompt change is rehearsed against the cases first.
4. **Human gate.** A person approves before anything leaves (`outbox.post_draft(..., approved_by=...)`). Duplicates and needs-a-person cases are held and never acted on.

## 2. The demo judges see by 8:00

Run: `uv run streamlit run demo.py`, with the pack's fictional data. The live demo is the gift flow only.

- Starting point: a fresh start (`bash scripts/dev.sh`), mock API at 127.0.0.1:8787, scenario data from the pack. The notice is `Dec 10, 2026. Juniper Circle gave $250 for volunteer training. Gift reference DEMO-017.`
- Steps in the demo:
  1. Paste the Juniper Circle notice and click Read notice. The row (date, donor, amount, purpose, reference) fills in on the laptop with no Claude call, with the source text beside it so the coordinator can check the amount.
  2. Click Approve row. The row joins the export and Claude drafts one thank-you that keeps the stated purpose ("volunteer training"), shown in an editable box. Claude sees the purpose and a placeholder for the donor, not the name.
  3. Download the CSV (date, donor, amount, purpose, reference, thank_you). Nothing is sent from the screen.
  4. Paste the same notice again. It is held as a duplicate: the total stays $250 and there is still one thank-you.
  5. Open "What we sent to Claude", then press Pause everything and Resume in the sidebar.
- Planted cases our prototype handles: Alex's-style duplicate gift (DEMO-017 pasted twice). In the casebook and logic, not on a screen yet: SU-ALEX (40 minutes, editing) then AX-08 (now 15 minutes), SU-0042 ("15 to 30 minutes" means a task up to 30), SU-0031 (needs step-free or remote work, the need is kept and the reason is not), SU-0044 (business owner, routed to the CRO), SU-0047 (Spanish, a fluent reviewer must sign off), and a soft sad message with no crisis words (goes to a person, never drafted).
- The four things the QWELL team asks to see:
  - A routine case without the Executive Director approving every step: yes. The coordinator approves the gift row, and Clayton is not in the loop.
  - A replay of a duplicate: yes. The same reference (or same date, donor and amount) is flagged and remembered for the session. A changed preference is not built.
  - A short update for the Executive Director: partly. `logic.activation_counts` reads the digest counts from the mock API (14 active, 2 inactive, 65 never activated, 1 paused, 2 withdrawn as of Dec 13), and the coordinator queue mockup shows how it could look. There is no digest screen yet.
  - Anonymous research kept apart from relationships: not touched by this track's demo. Nothing reads survey answers.
- Scorer output: none reported for this demo.
- What is simulated: all data is synthetic. Sending is simulated: nothing is emailed, and the mock outbox only records drafts as `recorded_not_sent`. Time comes from the mock clock.

### Evidence: casebook vs brittle rules
The big idea is tested with the same cases run three ways: brittle rules, no guidance, and the casebook. The comparison tables come from `sandbox/showcase/run.py` (Reuben) and are **not in the repo yet**. We report no results from them here. The failures we did observe in rehearsal are written down in `prompts/casebook.md` ("Failures we learned from") and on issue 2:
- **Stuck at 40:** with brittle rules, Alex stayed at 40 minutes a week after saying 15, so the next offer asked too much.
- **"Always use the low end":** "15 to 30 minutes" became 15, which matched nothing, so SU-0042 got no task. The casebook fixed it.
- **No time given:** SU-0044 and SU-0047 were offered the 4-hour food bank shift, and nothing said a person should take them.
- **Reminder rules nag:** they chased answers nobody needed and wrote "next week" instead of a date.
- **Crisis words miss soft phrasing:** "not sure how much longer I can keep doing this" passed the word list and reached Claude. The casebook and a second check in `logic.py` now send it to a person, but only widening `privacy.CRISIS` keeps such text from Claude in the first place (still to do).
- **Token limits:** in the rehearsal, 5 of 82 runs were cut off because Haiku's thinking counts toward `max_tokens`. `logic.py` now asks for 1500 and 2000.

## 3. How another volunteer runs it

- What they need: Python 3.12+ via `uv`, git and the GitHub CLI, and an Anthropic API key for the live Claude calls. Without a key, `DEMO_MODE=1` replays results saved in `demo_saved/`, though the gift row, duplicate check and CSV need no Claude call at all.
- Setup from a fresh clone:
  ```
  curl -LsSf https://astral.sh/uv/install.sh | sh
  gh repo clone Marfle-Bark/qwell-impact-lab && cd qwell-impact-lab
  uv sync && git config core.hooksPath .githooks
  cp .env.example .env     # then paste your own key into .env
  bash scripts/check_setup.sh
  uv run streamlit run demo.py
  ```
  `bash scripts/dev.sh` starts the mock API and the app together.
- Where settings live: the model is `DEFAULT_MODEL` in `gateway.py` (`claude-haiku-5-5`). Prompt wording is in `prompts/thank_you.txt` and `prompts/read_volunteer.txt`. The casebook is `prompts/casebook.md`, and a volunteer may add a case there in plain words. Don't loosen the hard rules in `GUARDRAILS.md` (crisis text never goes to AI, a person approves every message).
- How long setup takes: not timed yet. It is a short list of commands, and `check_setup.sh` confirms each step.
- How to run the fictional test cases: `uv run pytest` runs the tests (gateway, guardrails, outbox, privacy). `bash scripts/check_setup.sh` should show a check mark on every line and end with "All set." Then paste the DEMO-017 notice twice in `demo.py`: a pass means one row, one thank-you, $250, and a duplicate warning the second time.
- **How to pause it:** press **Pause everything** in the sidebar, or run `scripts/pause.py`, which creates a `PAUSED` file (or set `PAUSED=1`). While paused, the gateway makes no Claude calls and the outbox accepts no drafts, so nothing new is drafted or recorded. Items already on screen stay put. Press **Resume** (or delete the `PAUSED` file) to continue. Nothing is queued while paused and nothing is ever sent from this tool, so resuming cannot send anything twice.

## 4. What it costs after the free credits

The event's API credits run out. State what this costs QWELL each month at an example volume. The QWELL team's Planning Doc asks teams to aim for a $0 recurring software pilot and to show what still runs when AI credits run out. Planning estimates are fine if you label them as estimates.

- Example monthly volume (for example 40 signups, 60 gifts, 4 dashboard refreshes): 60 gift notices a month (an estimate). Each new gift makes one Claude call, for the thank-you draft. Duplicates make none.
- Model or models used, and why: Claude Haiku 5.5 ($0.10 in / $0.50 out per million tokens). A 3 to 4 sentence thank-you doesn't need a bigger model.
- Tokens per run, input and output, measured from your demo: 268 in and about 122 out per thank-you (three live demo runs, logs/api_usage.csv), about $0.00009 each. Reading the notice and checking for duplicates use no tokens.
- AI cost per month: about $0.005 at 60 gifts (60 × $0.00009). Even 1,000 gifts a month is under $0.10.
- Hosting and software per month: $0. It runs on a volunteer's laptop with free, open-source tools (Python, Streamlit).
- Volunteer minutes per month to run and review it: about 1 to 2 minutes a gift to check the row and edit the thank-you, so 1 to 2 hours for 60 gifts (an estimate).
- What still works if the AI budget is zero: everything except the draft. Reading the notice into a row, the duplicate hold and the CSV export are plain code with no Claude call. The thank-you box stays editable, so a volunteer writes it by hand. The pause button turns all Claude calls off.

An example of the arithmetic, using the list prices in [`starter/README.md`](starter/README.md): 120 runs a month at about 6,000 input and 1,000 output tokens each comes to about $0.13 a month on Claude Haiku 5.5, $2.64 on Claude Sonnet 5.5 and $5.28 on Claude Opus 5.5. Use your own measured token counts.

## 5. Decisions that stay with a person

The agent prepares; a person decides. Nothing is sent by this tool.

- Approve a gift row and its thank-you / the volunteer coordinator / the row beside its source text, a draft in QWELL's voice, a "check these numbers" warning if Claude wrote a number not in the source.
- Approve a first-task offer to a volunteer / the volunteer coordinator / the profile read from their own words, the matched task with a one-line reason (time, skill, remote), an offer draft with an opt-out line.
- Someone who may be in danger / a person, at once / the message shown in red with 988 (call or text), The Trevor Project 1-866-488-7386 (or text START to 678-678), Trans Lifeline 877-565-8860, and 911 in immediate danger. Never drafted, matched or summarized by Claude.
- A donor who wants to discuss a large gift, a reporter, a question about someone's own data, a complaint about a partner, a message that looks like a scam / the Executive Director or the operations lead, as on the `GUARDRAILS.md` hand-off list / a needs_person note with the reason. No draft.
- A business or partner inquiry (SU-0044) / the CRO / "business partnership: route to the CRO", no volunteer task.
- A message in another language (SU-0047) / a fluent reviewer / an optional AI draft, held until the reviewer signs off.
- A duplicate gift / the volunteer coordinator / the duplicate flag and the original reference, with nothing added and no new thank-you.
- Anything the agent isn't sure about / the volunteer coordinator / the reason, with no task offered.

## 6. Owner and backup

- Proposed owner at QWELL: General Operations Lead (acting as volunteer coordinator).
- Backup: Executive Director (Clayton Gibson), or whichever volunteer the Lead names as coordinator.
- Who on our team can answer questions in January: the Marfle-Bark/qwell-impact-lab repo on GitHub. Chris is `duckman1221` (topher).
- What the owner does each week: skim the "What we sent to Claude" panel and `logs/api_usage.csv` for calls and cost, clear the needs-a-person list by hand, add a casebook case whenever a draft felt wrong, and check the pause button works.

## 7. Portable export

- Format: CSV (gifts). The usage log is also CSV (`logs/api_usage.csv`).
- What it contains: one row per approved gift: date, donor, amount, purpose, reference and the thank-you draft. Volunteer profiles have no export yet. Duplicates are never in it.
- The command or button: **Download CSV** on the gift screen (`logic.export_csv`), which downloads `qwell_gifts.csv`.
- How to load it into another tool: open it in a spreadsheet, or import it into a CRM (Attio and similar) as a CSV and map the columns.
- Anything that lives only inside a paid or third-party service: only the thank-you drafting, and only when a person chooses it. The row, duplicate check and CSV run locally. The casebook and prompts are plain text files in the repo.

## 8. The January measure

- Measure: the share of volunteer signups that complete a first task within seven days, and how often the lead had to step in. For gifts, the number of duplicate thank-yous sent (target none) and the minutes spent per gift.
- How it's collected without extra volunteer work: from the GREATER activation counts the mock API already exposes (`/org/activation`, read by `logic.activation_counts`), plus the usage log. Counts of approvals can be added to the same log.
- Baseline (a planning estimate, labelled as one): as of Dec 13 in the pack's data, 65 of 84 signups were "never activated" (14 active, 2 inactive, 1 paused, 2 withdrawn). Staff time per gift and per signup is unverified, so measure it in the pilot.
- What would count as success after four weeks: QWELL sets the target. Our proposal is that the never-activated count is falling, no donor is thanked twice, and the Lead steps in only for the hand-off list.

## 9. Data and privacy

**What runs live tonight is the gift flow (`demo.py`).** The gift notice is parsed on
the laptop by a pattern, with no Claude call. The only thing sent to Claude is the
gift's stated purpose, with the donor's name swapped for P1, to draft a thank-you that
a person edits and approves. Numbers in the draft that aren't in the notice are flagged.
A duplicate notice is held for review, never thanked twice. The volunteer flow below is
built in `logic.py` and the casebook, but it isn't on screen yet; it's our next step.

- Pack files and mock API endpoints your prototype uses: `data/org-ops/volunteer-journey/`
  and `data/story/` (Alex Reyes), through the local mock API only:
  `GET /org/signups/{id}`, `GET /org/opportunities`, `GET /test-inbox`,
  `POST /org/assignments`, `POST /outbox`. No live QWELL system is ever contacted.
- Exactly which fields are sent to Claude, and which stay on the machine: from a signup,
  only `skills_free_text`, `availability_free_text` and `interests_free_text`; from an
  email, only its body. Before sending, names are swapped for P1, P2, ..., and emails,
  phone numbers, codes and member refs are removed. Everything else stays on the
  machine, including names, contact details, ids and anything on `privacy.NEVER_SEND`.
  Task matching is plain code with no Claude call. Every text sent is shown in the app
  under "What we sent to Claude". Access needs (remote or step-free) are kept as the
  need, never the reason: no disability or health detail goes in a summary.
- How contact preferences and opt-outs are honored for each purpose (fundraising appeals and program updates are separate):
  Offers go out only as drafts a named coordinator approves, posted to the mock outbox
  with purpose `volunteer_asks`. The outbox refuses (409) anyone on
  `do_not_contact.csv` or paused or opted out for that purpose, and we show that refusal
  as the right answer. We never work around it. We send no fundraising appeals.
- How research or survey data is kept apart from relationship records: this prototype
  doesn't read survey or research data at all. It works only with volunteer records.
- Confirm that no answer-key file went into a prompt, and that you used the scorer instead:
  confirmed. Track 1 has no scorer; we checked against the casebook of pack cases instead.
  Claude Code is blocked from reading `answer-keys/`, and `tests/test_guardrails.py`
  fails if our code or prompts mention them.
- What would need review before this touched real data:
  - **Crisis is never handled by AI.** A message that may come from someone in crisis is
    never drafted, matched or summarized. It goes straight to a person, shown in red with
    988, The Trevor Project (1-866-488-7386 or text START to 678-678), Trans Lifeline
    (877-565-8860) and 911. Detection is a word list plus Claude flagging
    `needs_person`, so soft wording can still slip through. A person should review this
    with crisis-line partners before real use.
  - **Other hand-offs need a person's sign-off:** a partner inquiry goes to the CRO, and
    a message in another language may get an AI draft, but a fluent person approves it
    first.
  - The casebook prompt quotes synthetic signups. With real data, examples must be
    invented or reduced to the need alone.
  - Real email delivery, consent records and data retention need QWELL's own review.

## 10. Repo

- Repo URL: https://github.com/Marfle-Bark/qwell-impact-lab (private until josie makes it public)
- MIT License in the repo's root: yes (`LICENSE`, MIT, QWELL Community Foundation)
- Commit or tag to judge: the `main` branch after the Track 1 pull requests are merged (the commit hash is listed in the PR).
- Screenshots or a short video (optional): mockups of the coordinator view (volunteer queue and volunteer detail, synthetic data, **mockups, not working software**) are in `mockups/coordinator/`. A closing story video of about 1:45 plays if the team is picked for the top 3.

---

Terms we use: QWELL, GREATER and LGBTQIA+ as QWELL uses them. Crisis resources: 988 Suicide & Crisis Lifeline (call or text 988), The Trevor Project 1-866-488-7386, Trans Lifeline 877-565-8860.
