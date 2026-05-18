from app.security import redact_direct_identifiers


def test_redacts_direct_identifiers() -> None:
    result = redact_direct_identifiers(
        "Email amina@example.com, phone +358 40 123 4567, NHS 943 476 5919."
    )

    assert result.count == 3
    assert "amina@example.com" not in result.text
    assert "+358 40 123 4567" not in result.text
    assert "943 476 5919" not in result.text


def test_leaves_clinical_context_readable() -> None:
    result = redact_direct_identifiers(
        "Patient reports chest tightness after climbing stairs. No fever."
    )

    assert result.count == 0
    assert "chest tightness" in result.text

