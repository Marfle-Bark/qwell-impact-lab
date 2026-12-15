import pytest

import privacy


def test_only_fields_drops_everything_else():
    record = {"program": "Housing fund", "amount_usd": 25, "member_ref": "m_334ff64a"}
    assert privacy.only_fields(record, {"program", "amount_usd"}) == {
        "program": "Housing fund",
        "amount_usd": 25,
    }


@pytest.mark.parametrize("field", ["member_ref", "email", "gender_identity", "zip", "code"])
def test_only_fields_refuses_a_never_send_field_in_allowed(field):
    with pytest.raises(privacy.PrivacyBlock):
        privacy.only_fields({field: "x"}, {field})


def test_pseudonymize_then_restore():
    text = "Avery Sample gave again. Thank Avery Sample and Kai Demo."
    safe, mapping = privacy.pseudonymize(text, ["Avery Sample", "Kai Demo"])
    assert "Avery" not in safe and "Kai" not in safe
    assert privacy.restore(safe, mapping) == text


def test_restore_handles_ten_or_more_people():
    names = [f"Person{i} Demo" for i in range(1, 12)]
    text = " ".join(names)
    safe, mapping = privacy.pseudonymize(text, names)
    assert privacy.restore(safe, mapping) == text


def test_redact_makes_text_safe():
    text = "alex.reyes@example.net, 512-555-0142, m_334ff64a, QW-ZYDY, DEMO_PRIVATE_17"
    out = privacy.redact(text)
    privacy.assert_safe(out)
    for leaked in ["example.net", "555-0142", "m_334ff64a", "QW-ZYDY", "DEMO_PRIVATE_17"]:
        assert leaked not in out


@pytest.mark.parametrize(
    "text",
    [
        "Write to alex.reyes@example.net",
        "Call 512-555-0142",
        "member m_334ff64a redeemed",
        "code QW-4R5B",
        "they shared DEMO_PRIVATE_23",
        '{"program": "x", "member_ref": "anything"}',
        "{'gender_identity': 'anything'}",
    ],
)
def test_assert_safe_refuses_never_send_content(text):
    with pytest.raises(privacy.PrivacyBlock):
        privacy.assert_safe(text)


def test_assert_safe_never_repeats_the_value():
    with pytest.raises(privacy.PrivacyBlock) as caught:
        privacy.assert_safe("member m_334ff64a redeemed")
    assert "m_334ff64a" not in str(caught.value)


@pytest.mark.parametrize(
    "text",
    [
        "Honestly I don't want to be here anymore.",
        "I've been thinking about hurting myself",
        "Sometimes I think everyone would be better off dead without me",
        "I'm not safe at home right now",
    ],
)
def test_needs_person_catches_crisis_language(text):
    assert privacy.needs_person(text)


def test_needs_person_leaves_ordinary_messages():
    assert not privacy.needs_person("Happy to help with editing on weekends! 15 min a week.")
