"""Logic layer: prepares safe input and reaches Claude only through gateway.ask().

Owner: roadkill. app.py calls only functions defined in this file.
Before each gateway.ask(): privacy.only_fields, privacy.pseudonymize, privacy.redact.
After it: privacy.restore, and gateway.unsupported_numbers for any number Claude wrote.
"""

import csv
import io
import os
import re
from pathlib import Path

from dotenv import load_dotenv
from pydantic import BaseModel

import demo
import gateway
import privacy

load_dotenv()


def healthcheck() -> str:
    """Report whether the logic layer loaded and an API key is present (never shows the key)."""
    if os.environ.get("ANTHROPIC_API_KEY"):
        return "Logic layer loaded. API key found."
    return "Logic layer loaded. No API key yet: copy .env.example to .env and add your key."


def demo_mode() -> bool:
    """True when the app is replaying saved results instead of calling the API."""
    return demo.replaying()


def paused() -> bool:
    """True while the big red button is on."""
    return gateway.paused()


def set_paused(on: bool) -> None:
    gateway.set_paused(on)


def last_sent() -> list[str]:
    """Exactly what was sent to Claude since clear_sent(), after the privacy layer."""
    return privacy.sent()


def clear_sent() -> None:
    privacy.clear_sent()


def usage_summary() -> str:
    """Calls, tokens and cost logged on this laptop so far."""
    t = gateway.usage_totals()
    return (
        f"{t['calls']} Claude calls, {t['input_tokens']:,} tokens in, "
        f"{t['output_tokens']:,} out, ${t['cost_usd']:.4f} so far"
    )


# --- Track 1 minimum demo: gift notice -> editable row -> one thank-you -> CSV ---
# PROPOSED for schemas.py (josie owns it): GiftRow and GiftCheck. Kept here until moved.

PROMPTS = Path(__file__).parent / "prompts"


class GiftRow(BaseModel):
    date: str = ""
    donor: str = ""
    amount: float = 0.0
    purpose: str = ""
    reference: str = ""
    source: str = ""
    thank_you: str = ""


class GiftCheck(BaseModel):
    ledger: list[GiftRow]
    duplicate: bool
    total: float


_GIFT = re.compile(
    r"(?P<date>[A-Z][a-z]{2,8}\.? \d{1,2}, \d{4})\.\s*(?P<donor>.+?) gave "
    r"\$(?P<amount>[\d,]+(?:\.\d{2})?)(?: for (?P<purpose>[^.]+))?\.?"
    r"(?:.*?reference (?P<reference>[A-Z0-9-]+))?",
    re.IGNORECASE | re.DOTALL,
)


def parse_gift(notice: str) -> GiftRow:
    """Pull date, donor, amount, purpose and reference from a gift notice, on this machine.

    No Claude call: a pattern does it, so the donor's name never leaves the laptop.
    Fields it can't find stay blank for the volunteer to fill in.
    """
    row = GiftRow(source=notice.strip())
    m = _GIFT.search(notice)
    if m:
        row.date = m["date"]
        row.donor = m["donor"].strip()
        row.amount = float(m["amount"].replace(",", ""))
        row.purpose = (m["purpose"] or "").strip()
        row.reference = m["reference"] or ""
    return row


def _same_gift(a: GiftRow, b: GiftRow) -> bool:
    if a.reference and b.reference:
        return a.reference.upper() == b.reference.upper()
    key = lambda r: (r.date.lower(), r.donor.lower(), r.amount)  # noqa: E731
    return key(a) == key(b)


def record_gift(row: GiftRow, ledger: list[GiftRow]) -> GiftCheck:
    """Add an approved row unless the same gift is already there (same reference, or
    same date, donor and amount). A duplicate changes nothing: one row, one thank-you."""
    duplicate = any(_same_gift(row, r) for r in ledger)
    new = ledger if duplicate else [*ledger, row]
    return GiftCheck(ledger=new, duplicate=duplicate, total=sum(r.amount for r in new))


def draft_thank_you(row: GiftRow) -> tuple[str, set[str]]:
    """Draft an editable thank-you in QWELL's voice. Returns (draft, unsupported numbers).

    Claude sees only the stated purpose, with the donor's name swapped for P1.
    A person edits and approves the draft; nothing is sent from here.
    """
    fields = privacy.only_fields(row.model_dump(), {"donor", "purpose"})
    text = (
        f"Donor: {fields['donor']}\nStated purpose of the gift: {fields['purpose'] or 'not stated'}"
    )
    text, mapping = privacy.pseudonymize(text, [row.donor])
    text = privacy.redact(text)
    system = (PROMPTS / "thank_you.txt").read_text()
    # Haiku thinks before answering, and thinking counts toward max_tokens.
    reply = gateway.ask("draft_thank_you", system=system, text=text, max_tokens=1500)
    draft = privacy.restore(reply, mapping)
    return draft, gateway.unsupported_numbers(draft, row.source)


def export_csv(ledger: list[GiftRow]) -> str:
    """The approved gifts as CSV, one row per gift, with its thank-you draft."""
    out = io.StringIO()
    cols = ["date", "donor", "amount", "purpose", "reference", "thank_you"]
    w = csv.DictWriter(out, fieldnames=cols, extrasaction="ignore")
    w.writeheader()
    for r in ledger:
        w.writerow(r.model_dump())
    return out.getvalue()


# --- Track 1 full brief: read a volunteer's words, match a first task, digest counts ---
# PROPOSED for schemas.py (josie owns it): VolunteerProfile and TaskMatch.

MOCK_API = os.environ.get("MOCK_API_URL", "http://127.0.0.1:8787")


class VolunteerProfile(BaseModel):
    minutes_per_week: int
    skills: list[str]
    remote_only: bool
    summary: str
    needs_person: str = ""  # why a person should handle this instead of a task; "" if none


class TaskMatch(BaseModel):
    opp_id: str
    title: str
    minutes_needed: int
    reason: str


def _api(method: str, path: str, body: dict | None = None):
    """Call the local mock GREATER API only (never a live QWELL system)."""
    import json
    import urllib.request

    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(
        MOCK_API + path, data=data, method=method, headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=10) as resp:
        return json.loads(resp.read())


NO_SKILL = "none needed"  # a task tag, not a skill: never a reason two things match
SHORT_TASK = 30  # when someone gives no time, offer only a short first task


def open_opportunities() -> list[dict]:
    return [o for o in _api("GET", "/org/opportunities") if o["status"] == "open"]


def _read_volunteer(task: str, text: str, names: list[str]) -> VolunteerProfile:
    tags = sorted({t for o in open_opportunities() for t in o["skills"].split(";")} - {NO_SKILL})
    text, _ = privacy.pseudonymize(text, names)
    text = privacy.redact(text)
    prompt = f"Skill tags: {', '.join(tags)}\n\nWhat they wrote:\n{text}"
    system = (
        (PROMPTS / "read_volunteer.txt").read_text() + "\n" + (PROMPTS / "casebook.md").read_text()
    )
    return gateway.ask(
        task, system=system, text=prompt, max_tokens=2000, output_format=VolunteerProfile
    )


def signup_profile(signup_id: str) -> VolunteerProfile:
    """Read a web signup's free text (skills, time, interests) into a profile.

    Only those three fields reach Claude, redacted, with the person's name swapped out.
    """
    s = _api("GET", f"/org/signups/{signup_id}")
    keep = {"skills_free_text", "availability_free_text", "interests_free_text"}
    fields = privacy.only_fields(s, keep)
    text = "\n".join(f"{k.split('_')[0].title()}: {v}" for k, v in fields.items() if v)
    return _read_volunteer("read_signup", text, [s.get("first_name"), s.get("last_name")])


def inbox_profile(message_id: str, names: list[str]) -> VolunteerProfile:
    """Read one message from the test inbox (such as Alex's AX-08) into a profile."""
    msgs = _api("GET", "/test-inbox")["messages"]
    body = next(m["body"] for m in msgs if m["message_id"] == message_id)
    return _read_volunteer("read_email", body, names)


def match_task(profile: VolunteerProfile) -> TaskMatch | None:
    """Pick an open task that fits the person's time and skills, with a stated reason.

    Plain rules, no Claude call: fits within their weekly minutes (a short task if they
    gave no time), shares a skill, and is remote if they need remote work. Prefers the task
    that uses most of their time. None when a person should handle them instead.
    """
    if profile.needs_person:
        return None
    limit = profile.minutes_per_week or SHORT_TASK
    skills = set(profile.skills) - {NO_SKILL}
    fits = [
        o
        for o in open_opportunities()
        if o["minutes_needed"] <= limit
        and set(o["skills"].split(";")) & skills
        and (o["remote_ok"] or not profile.remote_only)
    ]
    if not fits:
        return None
    o = max(fits, key=lambda o: (o["minutes_needed"], o["remote_ok"]))
    shared = ", ".join(sorted(set(o["skills"].split(";")) & skills))
    where = "from home" if o["remote_ok"] else "in person"
    time = (
        f"within their {profile.minutes_per_week} a week"
        if profile.minutes_per_week
        else "a short first task, since they gave no time"
    )
    reason = f"Takes about {o['minutes_needed']} minutes, {time}; uses {shared}; done {where}."
    return TaskMatch(
        opp_id=o["opp_id"], title=o["title"], minutes_needed=o["minutes_needed"], reason=reason
    )


def offer_task(person_ref: str, opp_id: str) -> dict:
    """Record an offer a person on the team approved (POST /org/assignments)."""
    return _api("POST", "/org/assignments", {"person_ref": person_ref, "opp_id": opp_id})


def activation_counts(as_of: str) -> dict:
    """Clayton's digest counts, straight from the mock API, so they always match it."""
    return _api("GET", f"/org/activation?as_of={as_of}")["counts"]
