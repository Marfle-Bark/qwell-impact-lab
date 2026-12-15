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
    reply = gateway.ask("draft_thank_you", system=system, text=text, max_tokens=300)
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
