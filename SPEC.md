# SPEC: Track 1, Modern Organization Operations

Owner: josie. Agreed in an interview at 7:30 PM, Dec 14, from roadkill's
`prompts/casebook.md` (the narrative we plan from). The track's rules are in
`tracks/1-organization-operations/CLAUDE.md`.

## User story
A QWELL **volunteer coordinator** reads each new volunteer's own words once, offers a
first task that fits their time, skills and access needs, and never asks them again what
they already said. Anything an agent shouldn't handle goes to a person. If a hand-off
needs the Executive Director, the story switches to them at that point.

## The demo at 8:20 (the one flow)
1. **Alex signs up (Nov 2).** `signup_profile("SU-ALEX")` gives 40 min a week, editing.
   `match_task` offers a short editing task, with its reason on screen.
2. **The coordinator approves the offer.** The offer draft goes to the mock outbox through
   `outbox.post_draft(draft, approved_by="<coordinator>")`. The screen shows
   `recorded_not_sent`.
3. **Alex emails (Nov 24, AX-08).** `inbox_profile("AX-08", names)` gives 15 min a week.
   The profile updates and nothing asks Alex again.
4. **Hand-offs (one batch).** These show in a "Needs a person" list with the reason, and
   no draft is made:
   - SU-0044 (business owner): route to the CRO.
   - SU-0047 (Spanish): an AI draft is allowed, but a fluent person must sign off before
     anything goes out.
   - The soft crisis message (casebook "Synthetic: a sad message"): see Hard rules.
   - SU-0042 (remote-only) and SU-0031 (step-free or remote) are **not** hand-offs. They
     are offered a doable remote task.

## Hard rules for this build
- **Crisis and emergencies: never AI.** A message that may come from someone in crisis
  is never drafted, matched or summarized by Claude. It goes straight to a person, shown
  at the top in red with 988 (call or text), The Trevor Project 1-866-488-7386 or text
  START to 678-678, Trans Lifeline 877-565-8860, and 911 in immediate danger. This applies
  whether the gateway refuses it (`NeedsPerson`) or `needs_person` says "may be in crisis".
- **Lower-impact hand-offs** (another language, a partner inquiry) may get an AI draft,
  but a named person signs off before it reaches the outbox.
- **Access needs:** when something would stop someone from doing a task, offer a task
  they can do (remote or step-free). Never state or store the reason (disability,
  health), only the need. The casebook example for SU-0031 should give the need, not the
  person's words about their disability (change requested from roadkill).
- People approve every outgoing message. The outbox's 409 for a paused or opted-out
  person is the right answer.

## Where a person decides (interview, 7:45 PM)
Always a person, never the agent:
- **A possible crisis.** No AI at all. The resources go on screen at once.
- **A large gift or money talk** (a big gift, a refund).
- **The press, or a complaint about a partner business.**
- **Someone asking about their own data** (what we hold, or deleting it).
- **Pack cases:** SU-0044 (business partnership: the CRO), SU-0047 (Spanish: a fluent
  person signs off on any AI draft), SU-0024 (asked for no extra donation emails, but
  `donors.csv` says opted in: a person settles which is true. Until then, honor the
  stricter one).
- Alex pausing fundraising appeals is **not** a judgment call. The opt-out is honored
  automatically per purpose, and the outbox refuses paused purposes.

**Guard against brittle rules.** A rule that's right on paper can be wrong in the
moment. roadkill's example: "remind me in 3 hours if I haven't followed up" fired while
everyone was asleep. So follow-ups happen once, at an agreed date and a sensible hour,
then stop, and a person can override any timing rule.

## Contract for tonight
The models stay in logic.py until after 8:00 (they move to schemas.py later). app.py may
call:
- The existing calls: `healthcheck`, `demo_mode`, `paused`, `set_paused`, `last_sent`,
  `clear_sent`, `usage_summary`.
- `logic.signup_profile(signup_id: str) -> VolunteerProfile`
- `logic.inbox_profile(message_id: str, names: list[str]) -> VolunteerProfile`
- `logic.match_task(profile: VolunteerProfile) -> TaskMatch | None` (None means a person
  should take it, or nothing fits)
- `logic.offer_task(person_ref: str, opp_id: str) -> dict`
- **Needed from roadkill:** `logic.send_offer(person_ref: str, match: TaskMatch,
  approved_by: str) -> dict`, which drafts the offer (from QWELL, with an opt-out line)
  and posts it with `outbox.post_draft`.

`VolunteerProfile`: minutes_per_week, skills, remote_only, summary, needs_person.
`TaskMatch`: opp_id, title, minutes_needed, reason.

## Out of scope tonight
The weekly digest (`activation_counts` exists; it's a next step in SUBMISSION.md), the
gift flow on screen, repeated nudges, real sending of any kind.
