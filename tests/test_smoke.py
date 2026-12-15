import logic


def test_healthcheck_returns_text():
    assert isinstance(logic.healthcheck(), str)


def test_pause_switch_round_trip():
    logic.set_paused(True)
    assert logic.paused()
    logic.set_paused(False)
    assert not logic.paused()


def test_usage_summary_starts_at_zero():
    assert logic.usage_summary().startswith("0 Claude calls")
