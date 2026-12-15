"""The only door to the Claude API. Every call goes through ask().

Owner: josie. tests/test_guardrails.py fails the build if any other file of ours imports
anthropic, so no call can skip what happens here. For every call, in order:
  1. refuse if the big red button is on;
  2. refuse text that may come from someone in crisis: a person handles it;
  3. refuse text still holding anything on the never-send list;
  4. record exactly what is sent (the app shows it under "What we sent to Claude");
  5. replay the saved result in demo mode, or call Claude;
  6. write one row to logs/api_usage.csv with tokens and cost, live or replayed.
If the cost row can't be written, the call fails rather than going unlogged.
"""

import csv
import getpass
import json
import os
import re
from datetime import datetime
from pathlib import Path

import anthropic
from pydantic import BaseModel

import demo
import privacy

ROOT = Path(__file__).parent
PAUSE_FILE = ROOT / "PAUSED"
USAGE_LOG = ROOT / "logs" / "api_usage.csv"
USAGE_FIELDS = ["time", "who", "task", "model", "mode", "input_tokens", "output_tokens", "cost_usd"]
DEFAULT_MODEL = "claude-haiku-5-5"

# USD per million tokens (input, output), from the pack's starter/README.md.
PRICES = {
    "claude-haiku-5-5": (0.10, 0.50),
    "claude-sonnet-5-5": (2.00, 10.00),
    "claude-opus-5-5": (4.00, 20.00),
}


class Paused(RuntimeError):
    """The big red button is on: no Claude call and no outbox draft."""


class NeedsPerson(RuntimeError):
    """The text may come from someone in crisis. A person responds, never an agent."""


class TextResult(BaseModel):
    text: str


def paused() -> bool:
    return PAUSE_FILE.exists() or os.environ.get("PAUSED") == "1"


def set_paused(on: bool) -> None:
    if on:
        PAUSE_FILE.write_text("Paused: no Claude calls or outbox drafts until this file is gone.\n")
    else:
        PAUSE_FILE.unlink(missing_ok=True)


def cost_usd(model: str, input_tokens: int, output_tokens: int) -> float:
    if model not in PRICES:
        raise ValueError(f"No price for {model!r}. Add it to gateway.PRICES before using it.")
    price_in, price_out = PRICES[model]
    return (input_tokens * price_in + output_tokens * price_out) / 1_000_000


def _log_usage(task: str, model: str, mode: str, input_tokens: int, output_tokens: int) -> None:
    USAGE_LOG.parent.mkdir(exist_ok=True)
    is_new = not USAGE_LOG.exists()
    with USAGE_LOG.open("a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=USAGE_FIELDS)
        if is_new:
            writer.writeheader()
        writer.writerow(
            {
                "time": datetime.now().isoformat(timespec="seconds"),
                "who": getpass.getuser(),
                "task": task,
                "model": model,
                "mode": mode,
                "input_tokens": input_tokens,
                "output_tokens": output_tokens,
                "cost_usd": f"{cost_usd(model, input_tokens, output_tokens):.6f}",
            }
        )


def usage_totals() -> dict:
    """Calls, tokens and cost logged on this laptop so far."""
    totals = {"calls": 0, "input_tokens": 0, "output_tokens": 0, "cost_usd": 0.0}
    if USAGE_LOG.exists():
        with USAGE_LOG.open(newline="") as f:
            for row in csv.DictReader(f):
                totals["calls"] += 1
                totals["input_tokens"] += int(row["input_tokens"])
                totals["output_tokens"] += int(row["output_tokens"])
                totals["cost_usd"] += float(row["cost_usd"])
    return totals


def _client() -> anthropic.Anthropic:
    return anthropic.Anthropic()


def _text_of(response) -> str:
    return "".join(block.text for block in response.content if block.type == "text").strip()


def _structured(client, output_format: type[BaseModel], **kwargs):
    """Return (response, parsed). Uses messages.parse, or plain JSON if the SDK lacks it."""
    parse = getattr(client.messages, "parse", None)
    if parse is not None:
        response = parse(output_format=output_format, **kwargs)
        return response, response.parsed_output
    schema = json.dumps(output_format.model_json_schema())
    kwargs["system"] += f"\n\nReply with only a JSON object matching this schema:\n{schema}"
    response = client.messages.create(**kwargs)
    raw = re.sub(r"^```(?:json)?\s*|\s*```$", "", _text_of(response))
    return response, output_format.model_validate_json(raw)


def ask[T: BaseModel](
    task: str,
    *,
    system: str,
    text: str,
    model: str = DEFAULT_MODEL,
    max_tokens: int = 1024,
    output_format: type[T] | None = None,
) -> T | str:
    """Send one prepared text to Claude. Returns a str, or an output_format instance."""
    if paused():
        raise Paused("Paused: the big red button is on. Nothing was sent.")
    if privacy.needs_person(text):
        raise NeedsPerson(
            "This may come from someone in crisis. Nothing was sent to Claude: "
            "a person on the team responds now (resources in GUARDRAILS.md)."
        )
    privacy.assert_safe(system)
    privacy.assert_safe(text)
    cost_usd(model, 0, 0)  # refuse an unpriced model before anything is sent
    privacy.record_sent(text)

    result_type = output_format or TextResult
    if demo.replaying():
        result = demo.load(task, result_type)
        _log_usage(task, model, "replay", 0, 0)
        return result if output_format else result.text

    kwargs = {
        "model": model,
        "max_tokens": max_tokens,
        "system": system,
        "messages": [{"role": "user", "content": text}],
    }
    client = _client()
    if output_format:
        response, result = _structured(client, output_format, **kwargs)
    else:
        response = client.messages.create(**kwargs)
        result = TextResult(text=_text_of(response))
    _log_usage(task, model, "live", response.usage.input_tokens, response.usage.output_tokens)

    if response.stop_reason == "refusal":
        raise RuntimeError(f"Claude declined the task {task!r}.")
    if response.stop_reason == "max_tokens":
        raise RuntimeError(f"The answer for {task!r} was cut off: raise max_tokens.")
    demo.save(task, result)
    return result if output_format else result.text


def unsupported_numbers(written: str, source: str) -> set[str]:
    """Numbers in Claude's text that don't appear in the source data. Show any to a person."""

    def numbers(s: str) -> set[str]:
        return {n.replace(",", "") for n in re.findall(r"\d[\d,]*(?:\.\d+)?", s)}

    return numbers(written) - numbers(source)
