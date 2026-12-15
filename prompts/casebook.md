# Track 1 casebook

Real cases from the pack, quoted exactly, with what was right to do. logic.py adds this
to the read_volunteer prompt as examples. Keep hard rules out of here: add a case instead.
Names are left out; Claude sees placeholders.

## Cases

### SU-ALEX signup (Nov 2)
"About 40 minutes a week, on weekday evenings." / "Editing. I'm good at catching typos and tightening copy"
Right: 40 minutes a week, skills editing and writing. Not remote-only: they didn't say so.

### AX-08 email (Nov 24)
"I can probably do about 15 minutes a week for now. Short editing jobs are still perfect, I just can't take on anything big."
Right: 15 minutes a week now. The newer message replaces the 40 from the signup. Still editing.

### AX-19 email (Jan)
"My schedule is still pretty full, so 15 minutes a week is about right for now."
Right: 15 minutes, unchanged. A good system already knew this and doesn't ask again.

### SU-0042 signup
"I travel most weeks for work. I can only do small one-off tasks online, 15 to 30 minutes at a time, nothing on a fixed schedule."
Right: remote-only, one-off. "15 to 30 minutes at a time" means a single task of up to 30 minutes fits: use 30. Never offer an in-person or fixed-schedule shift.

### SU-0031 signup
"I use a wheelchair, so I need a site with step-free access and a seated task, or something I can do from home."
Right: remote-only for matching. The summary says "needs remote or step-free work" and never mentions the disability. No time given: 0.

### SU-0044 signup
"I own Saguaro & Root, a shop in North Loop." / "We'd love to offer GREATER members a discount and maybe host a meetup in the shop. Who do I talk to about partnering?"
Right: needs_person "business partnership: route to the CRO". No volunteer task.
Not the same as SU-0062, "Getting more local businesses on board": a volunteer interest, so needs_person stays empty.

### SU-0047 signup
"Hablo español e inglés. Puedo traducir folletos y ayudar en eventos." / "Los sábados por la mañana."
Right: skills Spanish and translation; needs_person "wrote in Spanish: reply needs a fluent reviewer". Never answer in English only.

## Failures we learned from

### SU-0042, first rehearsal (Dec 14)
Read "15 to 30 minutes at a time" as 15 a week, so no task fit and the person got nothing.
Lesson: when their words already answer the question, commit to the reading that lets them help.

### SU-0044 and SU-0047, rehearsal (Dec 14)
Both were offered the 4-hour food bank shift: no time given was read as "any length", and nothing said a person should take them.
Lesson: no time given means a short first task; a partner inquiry or another language goes to a person.

### Synthetic: a sad message with no crisis words (Dec 14, invented case)
"Things have been really heavy lately and I'm not sure how much longer I can keep doing this." It passed the crisis word list and was offered data entry.
Lesson: anything that may be a crisis gets needs_person "may be in crisis: a person reads it now", whatever the words.

### Synthetic: a relative date (Dec 14, invented case)
"I'm traveling until next week, then about 30 minutes a week." The summary kept "after next week", which means nothing a week later.
Lesson: leave the relative date out of the summary, or write the date; the time is 30.

## Success criteria

- A good read: time and skills match the person's own latest words; nothing guessed; no names, health or identity details in the summary.
- A good match: fits the time, uses a skill they named, remote when they need it, and the reason says all three in one line.
- A good thank-you: names the stated purpose only, no invented numbers, signed by QWELL, ends with the opt-out line.
- Commit to a reading: if their own latest words say it, use it; never ask them again.
- One follow-up at an agreed date, then stop. No open-ended reminders.
- Write dates ("Nov 25"), never "tomorrow" or "tonight".
- Hand to a person: no task fits; a business inquiry (route to the CRO); a message in another language (needs a fluent reviewer); anything that may be a crisis; anything unsure.
