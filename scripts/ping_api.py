"""Two tiny API calls through the gateway: your key works, and structured results work.

Run: uv run python -m scripts.ping_api   (each call is logged with its cost, like any other)
"""

from dotenv import load_dotenv
from pydantic import BaseModel

import gateway

load_dotenv()
SYSTEM = "You are a connection test."
PROMPT = "Reply with exactly one word: pong"


class Pong(BaseModel):
    word: str


print(gateway.ask("ping", system=SYSTEM, text=PROMPT, max_tokens=20))
try:
    result = gateway.ask("ping_structured", system=SYSTEM, text=PROMPT, output_format=Pong)
    print(f"Structured results work: {result}")
except Exception as err:  # report any failure in plain words
    print(f"Structured results FAILED ({type(err).__name__}: {err}). Tell josie.")
print(f"Logged: {gateway.usage_totals()['cost_usd']:.6f} USD so far on this laptop.")
