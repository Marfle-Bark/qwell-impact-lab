"""The big red button. Stops every Claude call and outbox draft on this laptop.

Run: uv run python -m scripts.pause on | off | status
"""

import sys

import gateway

command = sys.argv[1] if len(sys.argv) > 1 else "status"
if command == "on":
    gateway.set_paused(True)
elif command == "off":
    gateway.set_paused(False)
elif command != "status":
    sys.exit("Usage: python -m scripts.pause on | off | status")
print("PAUSED: no Claude calls, no outbox drafts." if gateway.paused() else "Running.")
