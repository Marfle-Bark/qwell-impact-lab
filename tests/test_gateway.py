import csv
from types import SimpleNamespace

import pytest
from pydantic import BaseModel

import demo
import gateway
import privacy


class Pong(BaseModel):
    word: str


class FakeMessages:
    def __init__(self):
        self.calls = []

    def _response(self, **extra):
        return SimpleNamespace(
            content=[SimpleNamespace(type="text", text="pong")],
            usage=SimpleNamespace(input_tokens=1000, output_tokens=200),
            stop_reason="end_turn",
            **extra,
        )

    def create(self, **kwargs):
        self.calls.append(kwargs)
        return self._response()

    def parse(self, **kwargs):
        self.calls.append(kwargs)
        return self._response(parsed_output=kwargs["output_format"](word="pong"))


@pytest.fixture
def fake(monkeypatch):
    messages = FakeMessages()
    monkeypatch.setattr(gateway, "_client", lambda: SimpleNamespace(messages=messages))
    return messages


def logged_rows():
    with gateway.USAGE_LOG.open(newline="") as f:
        return list(csv.DictReader(f))


def test_live_call_is_logged_with_its_cost(fake):
    assert gateway.ask("ping", system="test", text="say pong") == "pong"
    [row] = logged_rows()
    assert row["task"] == "ping" and row["mode"] == "live"
    assert row["input_tokens"] == "1000" and row["output_tokens"] == "200"
    # Haiku: 1000 * $0.10/M + 200 * $0.50/M = $0.0002
    assert float(row["cost_usd"]) == pytest.approx(0.0002)


def test_structured_call_returns_the_model_and_is_logged(fake):
    assert gateway.ask("ping", system="test", text="say pong", output_format=Pong).word == "pong"
    assert len(logged_rows()) == 1


def test_paused_sends_nothing(fake):
    gateway.set_paused(True)
    with pytest.raises(gateway.Paused):
        gateway.ask("ping", system="test", text="say pong")
    assert fake.calls == [] and privacy.sent() == []


def test_crisis_text_goes_to_a_person_not_claude(fake):
    with pytest.raises(gateway.NeedsPerson):
        gateway.ask("triage", system="test", text="I don't want to live anymore")
    assert fake.calls == [] and privacy.sent() == []


def test_unsafe_text_is_refused_before_sending(fake):
    with pytest.raises(privacy.PrivacyBlock):
        gateway.ask("draft", system="test", text="Thank alex.reyes@example.net")
    assert fake.calls == []


def test_unpriced_model_is_refused_before_sending(fake):
    with pytest.raises(ValueError):
        gateway.ask("ping", system="test", text="say pong", model="some-other-model")
    assert fake.calls == []


def test_sent_text_is_recorded(fake):
    gateway.ask("ping", system="test", text="P1 gave [email]")
    assert privacy.sent() == ["P1 gave [email]"]


def test_record_then_replay(fake, tmp_path, monkeypatch):
    monkeypatch.setattr(demo, "SAVED", tmp_path / "saved")
    monkeypatch.setenv("DEMO_RECORD", "1")
    gateway.ask("ping", system="test", text="say pong")
    monkeypatch.setenv("DEMO_RECORD", "0")
    monkeypatch.setenv("DEMO_MODE", "1")
    assert gateway.ask("ping", system="test", text="say pong") == "pong"
    assert len(fake.calls) == 1  # the replay made no API call
    assert [r["mode"] for r in logged_rows()] == ["live", "replay"]


def test_unsupported_numbers():
    assert gateway.unsupported_numbers("18 of 25, 72%", "fulfilled 18, received 25, 72") == set()
    assert gateway.unsupported_numbers("about 30 people", "received 25") == {"30"}
