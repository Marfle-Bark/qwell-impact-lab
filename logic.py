"""Logic layer: prepares safe input and reaches Claude only through gateway.ask().

Owner: roadkill. app.py calls only functions defined in this file.
Before each gateway.ask(): privacy.only_fields, privacy.pseudonymize, privacy.redact.
After it: privacy.restore, and gateway.unsupported_numbers for any number Claude wrote.
"""

import os

from dotenv import load_dotenv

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
