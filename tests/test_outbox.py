import pytest

import gateway
import outbox

DRAFT = {"to": "alex.reyes@example.net", "channel": "email", "purpose": "program_updates"}


def test_refuses_without_a_named_approver():
    with pytest.raises(ValueError):
        outbox.post_draft(DRAFT, approved_by="  ")


def test_refuses_while_paused():
    gateway.set_paused(True)
    with pytest.raises(gateway.Paused):
        outbox.post_draft(DRAFT, approved_by="josie")


def test_refuses_any_host_but_the_local_mock(monkeypatch):
    monkeypatch.setattr(outbox, "MOCK_API", "https://example.org")
    with pytest.raises(ValueError):
        outbox.post_draft(DRAFT, approved_by="josie")
