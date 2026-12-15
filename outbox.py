"""Put an approved draft in the mock API's outbox. Nothing is ever delivered.

Owner: josie. A draft posts only after a named person approves it, only to the local
mock API, and never while the big red button is on.
"""

import json
import os
import urllib.error
import urllib.request
from urllib.parse import urlparse

import gateway

MOCK_API = os.environ.get("MOCK_API", "http://127.0.0.1:8787")
LOCAL_HOSTS = {"127.0.0.1", "localhost"}


class OutboxRefused(RuntimeError):
    """The mock refused the draft, for example a paused or opted-out recipient. Correct."""


def post_draft(draft: dict, *, approved_by: str) -> dict:
    """POST a draft (to, channel, purpose, subject, body) to the mock outbox."""
    if gateway.paused():
        raise gateway.Paused("Paused: the big red button is on. The draft was not posted.")
    if not approved_by.strip():
        raise ValueError("A person must approve a draft before it goes to the outbox.")
    if urlparse(MOCK_API).hostname not in LOCAL_HOSTS:
        raise ValueError("The outbox is only the local mock API, never a real service.")
    request = urllib.request.Request(
        f"{MOCK_API}/outbox",
        data=json.dumps(draft).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=10) as response:
            return json.load(response)
    except urllib.error.HTTPError as err:
        if err.code == 409:
            raise OutboxRefused(err.read().decode(errors="replace")) from err
        raise
