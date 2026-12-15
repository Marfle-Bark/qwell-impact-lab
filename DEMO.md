# Demo script (3 minutes)

Owner: Topher. Everyone rehearses from this file, so we all tell one story.
SUBMISSION.md section 2 describes the same run in writing for the judges.

**Narrator:** me, speaking as a QWELL volunteer coordinator. First person, my own day.
**Audience:** QWELL's team (Clayton Gibson, Executive Director, and the operations lead) and the judges.
**Key message (said three times: start, middle, end):** "Every person who offers to help hears back with a first task that fits, and a person at QWELL approves every message."
**Big idea:** humans give the weights through examples, not rules.

> **What is live (don't read aloud).** The live demo is the gift flow only: `uv run streamlit run demo.py`. Alex and volunteer matching are logic plus a casebook on main (`logic.py`, `prompts/casebook.md`, `SPEC.md`); the coordinator queue and detail screens are **mockups** (`mockups/coordinator/`). Say "next step" for them, never "here it is running". A ~1:45 closing story video plays if the team is picked for the top 3.

## Before we start
Fresh start: `bash scripts/dev.sh` (fresh mock clock and outbox), then `uv run streamlit run demo.py`. Have this notice ready to paste:
`Dec 10, 2026. Juniper Circle gave $250 for volunteer training. Gift reference DEMO-017.`
Backup: `DEMO_MODE=1` replays results saved in `demo_saved/`.

## Beat 1: The problem (0:00-0:30)

**Click path:** title screen of the gift log, nothing clicked yet.

**Say:**
> "Hi, I'm a volunteer coordinator at QWELL. Nobody here owns volunteer placement full-time, so when someone signs up on our website to help, that generous person can wait days to hear back. Of 84 signups, 65 have never been activated. And when a gift comes in, the platform sends the receipt, but I still type the gift record and the thank-you by hand.
> Every person who offers to help should hear back with a first task that fits, and a person at QWELL approves every message. That's what we're building toward, and tonight I'll show you the first piece working live: gifts."

## Beat 2: Live gift demo, with the planted duplicate (0:30-2:00)

**Click path:**
1. Paste the Juniper Circle notice into the paste box. Click **Read notice**.
2. Show the editable row (date, donor, amount, purpose, reference) with the source text beside it. Check the amount against the source.
3. Click **Approve row**. Show the editable thank-you and the **Download CSV** button.
4. Paste the same notice again and click **Read notice**. Show the duplicate warning, the total still at $250, and still one thank-you.

**Say:**
> "Here's a gift notice: Juniper Circle gave $250 for volunteer training. The row fills in on this laptop, no Claude call, with the original text right beside it so I can check the amount and wording myself. I can edit any field. I approve it.
> Now I get a thank-you in QWELL's voice that keeps their stated purpose, for me to edit, and a CSV that finance can check. Nothing is sent from here.
> Now the same notice arrives again, which happens all the time. It's held as a duplicate, the total stays $250, and there's still only one thank-you. No donor gets thanked twice."

**Middle, key message again:**
> "A person approves every message. Every person who offers to help hears back with a first task that fits, and I approve every message."

**Say if the thank-you draft isn't on screen:** "The thank-you is drafted for me to approve; nothing is sent."

**Next step, say it over the mockup or just say it (not live):** "The same approach is next for volunteers. The coordinator queue shows who is active, inactive or never activated, with a suggested first task for each." (Mockup: `mockups/coordinator/coordinator-queue.png`.) The logic already reads a volunteer's own words, like Alex's 40 minutes shrinking to 15, and suggests a task that fits, but that screen is not built yet.

## Beat 3: Privacy (2:00-2:30)

**Click path:**
1. Open **What we sent to Claude** at the bottom of the page. Show that the donor's name is a placeholder like P1 and no email, birth date or location appears.
2. Point to the approve step: the **Approve row** button, and the thank-you I edit before it goes anywhere.
3. Press **Pause everything** in the sidebar. Show "Paused: no Claude calls and no outbox drafts." Then press **Resume**.

**Say:**
> "Here's exactly what went to Claude: the stated purpose, and a placeholder where the donor's name was. The name, amount and source stay on this laptop.
> Every message waits for a person. And if anything looks wrong, this pause button stops all Claude calls and outbox drafts at once. A message that might come from someone in crisis never goes to Claude at all. It goes to a person, with 988, The Trevor Project at 1-866-488-7386 and Trans Lifeline at 877-565-8860."

## Beat 4: Cost and the casebook idea (2:30-3:00)

**Click path:** point at the usage line in the sidebar (Claude calls, tokens, cost for this demo). Then the CSV download.

**Say:**
> "Cost: the sidebar shows the calls, tokens and dollars for this run, and gift parsing costs nothing because it runs on this laptop. Reuben's cost section turns it into a monthly estimate.
> The big idea: we don't give Claude brittle rules. We give it real cases, quoted exactly, with what a good coordinator did. When we tried rules, Alex stayed at forty minutes after saying fifteen. Humans give the weights through examples, not rules. QWELL can add a case in plain words.
> Every person who offers to help hears back with a first task that fits, and a person at QWELL approves every message. QWELL could use this Monday."

## Track 1 questions answered

Questions from the Track 1 files, plus the questions JUDGING.md says judges ask at every demo. Answers say what the code and casebook actually do as of 7:50 PM Central. "Not built yet" means no code does it today.

1. **"How can someone who offers to help get a personal welcome, a suitable first assignment and a reason to return, even when the operations lead is off shift?"** (BRIEF.md) / **"How might we give everyone who offers to help a personal welcome, a first task that fits and a reason to come back, even when the operations lead is off shift?"** (README.md)
   The logic reads a signup's or email's own words into a profile and suggests an open task that fits their time and skills, with a one-line reason; a person approves before anything is recorded. The volunteer screens are mockups (`mockups/coordinator/`), not live; a welcome draft and a "reason to return" (follow-up after the first task) are next steps.
2. **"Explain which decisions depend on skills, interests, availability and contact preferences."** (BRIEF.md design prompt)
   The task match uses skills and weekly time, and remote-only when they say so; interests are read from the signup but are not used in matching. Contact preferences are not checked by the logic yet; the mock outbox refuses a paused or opted-out purpose.
3. **"Design how the system reconnects with someone after an assignment."** (BRIEF.md design prompt)
   Not built yet. The casebook's rule for it: one follow-up at an agreed date, then stop, with no open-ended reminders.
4. **Did a routine case run without the Executive Director approving every step?** (JUDGING.md)
   Yes by design: the coordinator approves the gift row and the task offer, and Clayton only reviews what needs him. The gift screen (`demo.py`) shows this live; the volunteer screen is a next step.
5. **When a duplicate, a changed preference or an exception came through, did the system remember its earlier decision and act on it?** (JUDGING.md)
   Duplicate: yes in the logic. The same gift reference (or same date, donor and amount) is flagged, the total stays $250, and there is one thank-you. Changed time: the casebook says Alex's newer message replaces the 40 minutes with 15. Changed contact preference: not built yet.
6. **Did the Executive Director get a short update with progress, the next action and anything that needs judgment?** (JUDGING.md)
   Partly. `activation_counts` reads the digest counts straight from the mock API (14 active, 2 inactive, 65 never activated, 1 paused, 2 withdrawn as of Dec 13), but no digest screen or next-action list is built yet.
7. **Is anonymous research kept apart from identifiable community relationships?** (JUDGING.md)
   The volunteer reading sends only skills, availability and interests, redacted, with names swapped for placeholders, and nothing reads survey answers. OPP-201's cue says the volunteer sees the invitation, never anyone's answers.
8. **Can another volunteer run it, what does it cost after the free AI credits, and which decisions still belong to a person?** (JUDGING.md)
   Setup is `uv sync` and `bash scripts/dev.sh`, and one sidebar button pauses everything. Cost comes from the measured log via `uv run python -m scripts.cost_report --runs-per-month 120` (Reuben's section 4), and gift parsing costs nothing. A person approves every message and handles anything marked needs_person: no task fits, a business inquiry, another language, a possible crisis, or anything unsure.
9. **Does the system remember what Alex said, change its behavior, and spare Clayton from managing every interaction?** (docs/the-challenge.md)
   It remembers Alex's latest words and changes the suggested task from a 40-minute fit to a 15-minute one, and the casebook says not to ask again. Clayton is not in the loop for routine offers; a digest screen for him is not built yet.
10. **Could a judge from QWELL say "we'd use this Monday"?** (JUDGING.md)
    The gift flow (checked row, duplicate flag, one thank-you, CSV) is ready to use today in `demo.py`; the volunteer reading and match are logic only, so QWELL would use them after a screen is built; the gift screen runs live in `demo.py`, and the volunteer screen is a next step.

## If something breaks on stage
1. Set `DEMO_MODE=1` in .env on the demo laptop and restart (`bash scripts/dev.sh`).
   The saved results appear with a visible note. Say so: "the venue Wi-Fi dropped, so
   these are results we recorded earlier."
2. Still stuck: show the backup screenshots in `mockups/demo-screenshots/`.
3. Say what happened in one sentence and keep telling the story.

## Roadmap

**What QWELL can use Monday**
- Gift notice to an editable, checked row, one thank-you draft for a person to approve, and a CSV for finance, with a repeated notice held as a duplicate (live in `demo.py`).
- The pause button, "What we sent to Claude", and the cost log.

**Built as logic, no screen yet**
- A volunteer's signup or email read into a profile, with a first task that fits and a stated reason, guided by the casebook of real cases (`logic.py`, `prompts/casebook.md`, `SPEC.md`), and a needs-a-person hand-off with crisis resources.

**Next steps**
- Volunteer coordinator screens: the queue of active, inactive and never-activated people with a suggested first task, and the volunteer detail with approve (mockups in `mockups/coordinator/`).
- A welcome message, one follow-up at an agreed date, and per-purpose contact preferences (appeals and program updates separate).
- A short digest for Clayton from the activation counts (14 active, 2 inactive, 65 never activated, 1 paused, 2 withdrawn as of Dec 13).
- Showcase tables running the same cases through brittle rules vs. no guidance vs. the casebook (Reuben, `sandbox/showcase/`); more casebook cases from josie's interviews about Alex's day and Clayton's week.
- Gateway: widen crisis-word detection in `privacy.py`, which currently misses softer phrasing such as "I'm not sure how much longer I can keep doing this".
- Record `demo_saved/` with `DEMO_RECORD=1` so the demo still runs offline if the Wi-Fi drops.

---
If the team is picked for the top-3 longer presentation, a ~1:45 closing story video tells a short version of this story at the end.
