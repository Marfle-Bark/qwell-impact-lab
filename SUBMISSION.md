# Submission template

Copy this file to the root of your team's repo as `SUBMISSION.md`, fill in every section, and send your repo link to the organizers by **8:00 pm**. Short answers are fine. Judges read it alongside your demo (see [`JUDGING.md`](JUDGING.md)), and QWELL uses it to decide what to pick up in January.

Everything built at the Impact Lab is open source and donated to QWELL. Keep API keys, real names of members or donors, and real contact details out of this file and your repo.

## 1. Team and track

- Team name:
- Team members (as you'd like to be credited; first names or GitHub handles are enough):
- Track: Modern Organization Operations / Revenue and Community Manager Agents / Impact Dashboards / Privacy-First by Design
- How far you got: the minimum demo on your track page, or which parts of the full brief in your track's `BRIEF.md`:
- The QWELL user named in the brief (a role, for example the Executive Director):

**Summary.** One paragraph: what you built, who at QWELL uses it, and what changes for them.

## 2. The demo judges see by 8:00

Describe the run you'll show, step by step, using the pack's fictional data. The QWELL team asks every team to show these four things:

- A routine case that runs without the Executive Director approving every step.
- A replay of a duplicate, a changed preference or an exception, and how the system remembers its earlier decision.
- A short update for the Executive Director with progress, the next action and anything that needs a person's judgment.
- Anonymous research kept apart from identifiable community relationships, where your track touches either one.

Fill in:

- Starting point (scenario clock time, files and endpoints used):
- Steps in the demo:
- Planted cases your prototype handles (for example Alex's duplicate gift, the opted-out business, the withheld cell, the crisis message):
- Scorer output, if your track has a scorer in `tools/`:
- What is simulated (sending, time, data feeds):

## 3. How another volunteer runs it

Write this for a QWELL volunteer who wasn't at the event and has an hour.

- What they need (language version, packages, accounts, an API key):
- Setup from a fresh clone, as commands they can paste:
- Where settings live (model, schedule, thresholds, message templates) and which ones they may change:
- How long setup takes, in minutes:
- How to run the fictional test cases, and what a passing run looks like:
- **How to pause it:** the single step that stops every agent action, what happens to drafts or queued items while it's paused, and how to resume without sending anything twice.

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

List each decision your prototype leaves to a person, who makes it (a role), and what the agent prepares so that person can decide quickly.

At a minimum, a person handles everything on the hand-off list in [`GUARDRAILS.md`](GUARDRAILS.md): someone who may be in danger, a donor who wants to discuss a large gift, a reporter, a question about someone's own data, a complaint about a partner, a message that looks like a scam, and anything the agent isn't sure about. Add the decisions your track raises, such as an individualized ask, a partnership commitment, releasing a research number, or a pass or hold decision on a new data field.

- Decision / who decides / what the agent prepares:
- Decision / who decides / what the agent prepares:

## 6. Owner and backup

The real impact comes when winning projects keep working with QWELL after the night.

- Proposed owner at QWELL (a role):
- Backup (a role):
- Who on your team can answer questions in January, and how QWELL reaches them (a GitHub handle is enough):
- What the owner does each week to keep it running:

## 7. Portable export

QWELL should be able to take its records out and load them somewhere else.

- Format (CSV, JSON or Markdown):
- What it contains (for example each record's stage, source, contact permissions and next action):
- The command or button that produces it:
- How to load it into another tool (a spreadsheet, Mailchimp, Attio, another CRM):
- Anything that lives only inside a paid or third-party service:

## 8. The January measure

Name what QWELL should measure in a January pilot to see whether this helps. The QWELL team's drafts suggest these; use them or replace them:

- Modern Organization Operations: share of signups completing a first task within seven days, repeat contributions, unassigned signups, and how often the lead had to step in.
- Revenue and Community Manager Agents: relevant replies, qualified conversations, suppressed duplicates, and volunteer minutes per relationship advanced.
- Impact Dashboards: the lag from a source update to a usable view.
- Privacy-First by Design: whether a second volunteer can rerun the passing and failing cases and explain exactly what moves to a new device, and the review time for one proposed collection change.

Baseline staff time is unverified, so measure it in the pilot.

- Measure:
- How it's collected without extra volunteer work:
- Baseline (a planning estimate, labelled as one):
- What would count as success after four weeks:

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

- Repo URL:
- MIT License in the repo's root (required for judging; copy [`LICENSE`](LICENSE) from this pack): yes / no
- Commit or tag to judge:
- Screenshots or a short video (optional):
