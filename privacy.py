"""Privacy layer: what may reach the Claude API, and a record of what did.

Owner: josie. Order before any API call: only_fields -> pseudonymize -> redact.
gateway.ask() then runs needs_person and assert_safe itself and records what it sends,
so nothing on the never-send list reaches Claude even if a step above is skipped.
"""

import re

# Fields that never reach Claude, from the pack's data/privacy/recovery/field_policy.json
# rules for agent context, GUARDRAILS.md, and the pack's own column names.
NEVER_SEND = frozenset(
    {
        # account, member and device links
        "member_ref",
        "anonymous_id",
        "account_id",
        "user_id",
        "session_id",
        "contact_id",
        "person_id",
        "device",
        "device_id",
        "device_fingerprint",
        "device_model",
        "user_agent",
        "advertising_id",
        "idfa",
        "gaid",
        "android_id",
        "push_token",
        "screen_resolution",
        # contact details and names (pseudonymize names into the text instead)
        "email",
        "donor_email",
        "from_email",
        "from_address",
        "to_address",
        "public_email",
        "contact_email",
        "phone",
        "public_phone",
        "display_name",
        "first_name",
        "last_name",
        "last_initial",
        "donor_first_name",
        "donor_last_name",
        "donor_name",
        "contact_name",
        "from_name",
        # location
        "zip",
        "donor_zip",
        "area_zips",
        "street_address",
        "address",
        "lat",
        "lng",
        "lon",
        "latitude",
        "longitude",
        "coordinates",
        "gps",
        "geohash",
        "location",
        "precise_location",
        # network and tracking
        "ip",
        "ip_address",
        "client_ip",
        "remote_addr",
        "x_forwarded_for",
        "ga_client_id",
        "gclid",
        "fbclid",
        "fbp",
        "utm_source",
        "utm_medium",
        "utm_campaign",
        "tracking_id",
        "pixel_id",
        # age checks: collected to confirm adults, never displayed or sent
        "birth_month",
        "birth_year",
        "birthdate",
        "date_of_birth",
        # recovery secrets and redemption codes
        "recovery_code",
        "recovery_proof",
        "proof",
        "recovery_verifier",
        "session_token",
        "token",
        "password",
        "code",
        # survey answers, ids and demographics: these stay in the research store
        "answers",
        "anything_else",
        "submission_id",
        "response_id",
        "submitted_at",
        "gender_identity",
        "sexual_orientation",
        "race_ethnicity",
        "disability",
        "housing",
        "age_band",
        "lack_companionship",
        "feel_left_out",
        "feel_isolated",
        "loneliness_score",
        "part_of_a_community",
        "feel_valued_member",
        "visited_affirming_business_30d",
        "interested_in_meetups",
        "importance_supporting_queer_businesses",
    }
)

EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
PHONE = re.compile(r"(?:\+?1[\s.-]?)?\(?\d{3}\)?[\s.-]?\d{3}[\s.-]?\d{4}")
MEMBER_REF = re.compile(r"\bm_[0-9a-f]{8}\b")
REDEMPTION_CODE = re.compile(r"\bQW-[A-Z0-9]{4}\b")
SURVEY_MARKER = re.compile(r"DEMO_PRIVATE_\d+")
NEVER_SEND_KEY = re.compile(
    r"[\"'](" + "|".join(sorted(map(re.escape, NEVER_SEND))) + r")[\"']\s*:"
)

# Words that suggest someone may be in crisis. A match is routed to a person at once;
# it is deliberately broad, because a false alarm costs a minute and a miss costs more.
CRISIS = re.compile(
    r"suicid|kill (?:my ?self|myself)|end (?:my life|it all)|take my (?:own )?life|"
    r"want(?:ed)? to die|wish i (?:was|were) dead|better off dead|no reason to live|"
    r"self[- ]?harm|hurt(?:ing)? myself|harm(?:ing)? myself|cut(?:ting)? myself|overdos|"
    r"can'?t go on|don'?t want to (?:be here|live)|not safe at home|in danger",
    re.IGNORECASE,
)

_sent: list[str] = []


class PrivacyBlock(ValueError):
    """Text or a field that must not reach Claude. The message names the kind, never the value."""


def only_fields(record: dict, allowed: set[str]) -> dict:
    """Keep just the fields a task needs. Anything not listed never leaves the app."""
    forbidden = sorted(set(allowed) & NEVER_SEND)
    if forbidden:
        raise PrivacyBlock(f"Never-send field in ALLOWED: {', '.join(forbidden)}")
    return {key: value for key, value in record.items() if key in allowed}


def pseudonymize(text: str, names: list[str]) -> tuple[str, dict[str, str]]:
    """Replace each name with P1, P2, ... and return the text and the mapping back."""
    mapping: dict[str, str] = {}
    # Longest names first, so "Avery Sample" is replaced before "Avery" alone.
    for name in sorted(set(filter(None, names)), key=len, reverse=True):
        token = f"P{len(mapping) + 1}"
        pattern = re.compile(rf"\b{re.escape(name)}\b", re.IGNORECASE)
        text, count = pattern.subn(token, text)
        if count:
            mapping[token] = name
    return text, mapping


def restore(text: str, mapping: dict[str, str]) -> str:
    """Put the real names back into Claude's reply, for the person using the app."""
    # Highest numbers first, so P1 never matches inside P10.
    for token in sorted(mapping, key=lambda t: int(t[1:]), reverse=True):
        text = re.sub(rf"\b{token}\b", mapping[token], text)
    return text


def redact(text: str) -> str:
    """Replace emails, phone numbers, member refs, redemption codes and survey markers."""
    text = EMAIL.sub("[email]", text)
    text = PHONE.sub("[phone]", text)
    text = MEMBER_REF.sub("[member]", text)
    text = REDEMPTION_CODE.sub("[code]", text)
    return SURVEY_MARKER.sub("[withheld]", text)


def assert_safe(text: str) -> None:
    """Refuse text that still holds anything on the never-send list."""
    checks = [
        (EMAIL, "an email address"),
        (PHONE, "a phone number"),
        (MEMBER_REF, "a member_ref"),
        (REDEMPTION_CODE, "a redemption code"),
        (SURVEY_MARKER, "a survey marker"),
    ]
    for pattern, kind in checks:
        if pattern.search(text):
            raise PrivacyBlock(f"Not sent: the text contains {kind}. Run privacy.redact() first.")
    key = NEVER_SEND_KEY.search(text)
    if key:
        raise PrivacyBlock(f"Not sent: the text contains the never-send field {key.group(1)}.")


def needs_person(text: str) -> bool:
    """True when text may come from someone in crisis. A person responds, never an agent."""
    return bool(CRISIS.search(text))


def record_sent(text: str) -> None:
    """Note exactly what is about to be sent, so the app can show it."""
    _sent.append(text)


def sent() -> list[str]:
    return list(_sent)


def clear_sent() -> None:
    _sent.clear()
