import pytest

import gateway
import privacy


@pytest.fixture(autouse=True)
def isolated(tmp_path, monkeypatch):
    """Every test gets its own pause file, cost log and sent-record, and no demo modes."""
    monkeypatch.setattr(gateway, "PAUSE_FILE", tmp_path / "PAUSED")
    monkeypatch.setattr(gateway, "USAGE_LOG", tmp_path / "logs" / "api_usage.csv")
    monkeypatch.delenv("PAUSED", raising=False)
    monkeypatch.delenv("DEMO_MODE", raising=False)
    monkeypatch.delenv("DEMO_RECORD", raising=False)
    privacy.clear_sent()
    yield
    privacy.clear_sent()
