# Demo script (3 minutes)

Owner: Topher. Everyone rehearses from this file at 7:15, so we all tell one story.
SUBMISSION.md section 2 describes the same run in writing for the judges.

**Narrator:** me, speaking as a QWELL volunteer coordinator. First person, my own day.
**Audience:** QWELL's team (Clayton Gibson, Executive Director, and the operations lead) and the judges.
**Key message (said three times: start, middle, end):** "Every person who offers to help hears back with a first task that fits, and a person at QWELL approves every message."

> **Build status, for the team (don't read aloud).** As of 7:30 PM Central, `app.py` on topher and on main still has only the starter screen: the sidebar "Pause everything" / "Resume" button, the usage line, and "What we sent to Claude". The gift screen and the volunteer welcome are issue 2 items and are not built yet. The Track 1 logic is merged on main (gift parsing, duplicate check, thank-you draft, CSV) and on roadkill (volunteer reading, task match, casebook, needs_person hand-off). topher has not merged it yet. Click paths below follow issue 2's gift screen spec and the `logic.py` functions. Anything marked **[if built]** is shown only if it is on screen by 8:20; otherwise say the line over the logic output or skip it.

## Before we start
Fresh start: `bash scripts/dev.sh` (fresh mock clock and outbox). Have the gift notice ready to paste:
`Dec 10, 2026. Juniper Circle gave $250 for volunteer training. Gift reference DEMO-017.`

## Beat 1: The problem (0:00–0:30)

**Click path:** title screen of the app, nothing clicked yet. Optionally hold up the gift notice text on a slide or in the paste box, unsubmitted.

**Say:**
> "Hi, I'm a volunteer coordinator at QWELL. Nobody here owns volunteer placement full-time, so when someone signs up on our website to help, that generous person can wait days to hear back. And when a gift comes in, the platform sends the receipt, but I still type the gift record and the thank-you by hand.
> "So how can someone who offers to help get a personal welcome, a suitable first assignment and a reason to return, even when the operations lead is off shift? Here's our answer.
> Every person who offers to help should hear back with a first task that fits, and a person at QWELL approves every message. That's what I'll show you tonight."

## Beat 2: Live flow, with the planted duplicate (0:30–2:00)

### 2a. Gift notice, then the same notice again (about 0:45)
**Click path:**
1. Paste the Juniper Circle notice into the paste box. Submit.
2. Show the editable row (date, donor, amount, purpose, reference) with the source text beside it. Check the amount against the source.
3. Click approve. Show the editable thank-you and the CSV download.
4. Paste the same notice again. Show the duplicate flag, the total still at $250, and still one thank-you.

**Say:**
> "Here's a gift notice: Juniper Circle gave $250 for volunteer training. The row fills in on this laptop, no Claude call, with the original text right beside it so I can check the amount and wording myself. I approve it. Then I get a thank-you in QWELL's voice that keeps their stated purpose, for me to edit, and a CSV finance can check.
> Now the same notice arrives again, which happens all the time. It's flagged as a duplicate, the total stays $250, and there's still only one thank-you. No donor gets thanked twice."

> "The same notice came back, and the app remembered it had already recorded this gift."

**Say if the thank-you draft isn't on screen:** "The thank-you is drafted for me to approve; nothing is sent."

### 2b. Alex's welcome and first task (about 0:45) **[if built]**
**Click path:**
1. Open Alex's web signup (SU-ALEX, Nov 2). Alex Reyes, they/them, fictional: about 40 minutes a week, editing.
2. Show the profile and the suggested first task, with the one-line reason (fits their time, uses editing, done from home).
3. Show the draft welcome. Point at the approve step: I approve before anything goes to the outbox.
4. Advance the clock to `availability_drop`. Open Alex's Nov 24 email (AX-08): they can do about 15 minutes a week now.
5. Show the plan adjust to a shorter editing task that fits 15 minutes.

**Say:**
> "Now a volunteer. Alex signed up offering about 40 minutes a week for editing. The app reads what Alex wrote and suggests a first editing task, with the reason it fits. I read it, I approve it, and Alex hears back.
> A few weeks later Alex emails: a new job, and now it's about 15 minutes a week. The app picks up their latest words and adjusts to a shorter editing task, without asking Alex again. And none of this waited on Clayton."

**Middle, key message again:**
> "Alex hears back with a first task that fits, and I approved every message."

**[if built] Clayton's digest:** show the counts, which must match `GET /org/activation`: 14 active, 2 inactive, 65 never activated, 1 paused, 2 withdrawn. Say: "Clayton sees in one place who is still waiting."

## Beat 3: Privacy (2:00–2:30)

**Click path:**
1. Open "What we sent to Claude" at the bottom of the page. Show that names are placeholders like P1 and no email, birth date, location or member_ref appears.
2. Point to where a person approves: the approve button on the gift row and on the welcome.
3. Press "Pause everything" in the sidebar. Show "Paused: no Claude calls and no outbox drafts." Then press "Resume".

**Say:**
> "Here's exactly what went to Claude. The donor's name and Alex's name are swapped for placeholders, volunteer data stays on this laptop, and no email, birth date or location is sent or shown.
> Every message waits for a person. And if anything looks wrong, this pause button stops all Claude calls and outbox drafts at once."

**If a message needs a person (needs_person):** show the reason on screen with the crisis resources: 988 Suicide & Crisis Lifeline (call or text 988), The Trevor Project 1-866-488-7386, Trans Lifeline 877-565-8860.

## Beat 4: Cost and Monday (2:30–3:00)

**Click path:** point at the usage line in the sidebar (Claude calls, tokens, cost so far). Then the CSV download.

**Say:**
> "Cost: the sidebar shows the calls and tokens from this run. Reuben's cost report turns that into a monthly estimate for 120 runs, and gift parsing itself costs nothing because it runs on this laptop.
> On Monday, QWELL could paste a gift notice, get a checked row, one thank-you to approve and a CSV, and give a new volunteer like Alex a first task that fits their time.
> Every person who offers to help hears back with a first task that fits, and a person at QWELL approves every message. QWELL could use this Monday."

## Track 1 questions answered

Questions from the Track 1 files, plus the questions JUDGING.md says judges ask at every demo. Answers say what the code and casebook actually do as of 7:30 PM Central. "Not built yet" means no code does it today.

1. **"How can someone who offers to help get a personal welcome, a suitable first assignment and a reason to return, even when the operations lead is off shift?"** (BRIEF.md) / **"How might we give everyone who offers to help a personal welcome, a first task that fits and a reason to come back, even when the operations lead is off shift?"** (README.md)
   The logic reads a signup's or email's own words into a profile and suggests an open task that fits their time and skills, with a one-line reason; a person approves before anything is recorded. A welcome draft and a "reason to return" (follow-up after the first task) are not built yet, and the screens for this are not in `app.py` yet.
2. **"Explain which decisions depend on skills, interests, availability and contact preferences."** (BRIEF.md design prompt)
   The task match uses skills and weekly time, and remote-only when they say so; interests are read from the signup but are not used in matching. Contact preferences are not checked by the logic yet; the mock outbox refuses a paused or opted-out purpose.
3. **"Design how the system reconnects with someone after an assignment."** (BRIEF.md design prompt)
   Not built yet. The casebook's rule for it: one follow-up at an agreed date, then stop, with no open-ended reminders.
4. **Did a routine case run without the Executive Director approving every step?** (JUDGING.md)
   Yes by design: the coordinator approves the gift row and the task offer, and Clayton only reviews what needs him. The gift and volunteer screens are not in `app.py` yet, so this is shown live only once they are.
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
    The gift logic (checked row, duplicate flag, one thank-you, CSV) and the volunteer reading and match are ready to use once the screen is built; the gift screen in `app.py` is still to do.

## If something breaks on stage
1. Set `DEMO_MODE=1` in .env on the demo laptop and restart (`bash scripts/dev.sh`).
   The saved results appear with a visible note. Say so: "the venue Wi-Fi dropped, so
   these are results we recorded earlier."
2. Still stuck: show the backup screenshots in `mockups/demo-screenshots/`.
3. Say what happened in one sentence and keep telling the story.

## Roadmap

**What QWELL can use Monday**
- Gift notice to an editable, checked row, one thank-you draft for a person to approve, and a CSV for finance, with a repeated notice flagged as a duplicate (logic merged on main).
- Volunteer signup and email read into a profile, with a first task that fits and a stated reason, guided by the casebook of real cases (logic on main and roadkill).
- The pause button, "What we sent to Claude", and the cost log (team layer on main).
- The gift demo screen in `app.py` is still to be built (issue 2, top priority for Chris).

**Next steps**
- josie: casebook interviews with Claude about a day in the life of Alex (40 minutes a week for editing, later 15) and about Clayton's week reading the digest (14 active, 2 inactive, 65 never activated, 1 paused, 2 withdrawn), posted as cases on issue 2.
- Reuben: showcase failure tables running the same cases through brittle rules vs. no guidance vs. the casebook, as evidence that human judgement in cases beats brittle rules.
- Gateway: widen crisis-word detection in `privacy.py`, which currently misses softer phrasing such as "I'm not sure how much longer I can keep doing this".
- Saved demo: record `demo_saved/` with `DEMO_RECORD=1` once the gift screen exists, so the demo still runs offline if the Wi-Fi drops.
- josie: make the repo public before 8:00.

---
If the team is picked for the top-3 longer presentation, a 2-minute closing video tells a short version of this story at the end.
