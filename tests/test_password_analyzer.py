
import pytest

from security.password_analyzer import (
    analyze_password,
    estimate_entropy,
    estimate_character_pool,
    is_common_password,
    has_repeated_characters,
    has_sequential_pattern,
)


def test_empty_password_analysis():
    result = analyze_password("")

    assert result["score"] == 0
    assert result["strength"] == "Very Weak"
    assert result["entropy_bits"] == 0.0


def test_common_password_detection():
    assert is_common_password("password") is True


def test_common_password_case_insensitive():
    assert is_common_password("PASSWORD") is True


def test_non_common_password():
    assert is_common_password("Unique-Example-987!") is False


def test_entropy_for_empty_password():
    assert estimate_entropy("") == 0.0


def test_entropy_for_password():
    entropy = estimate_entropy("Abc123!@#")

    assert entropy > 0


def test_character_pool_estimation():
    pool = estimate_character_pool("Abc123!")

    assert pool > 0


def test_repeated_character_detection():
    assert has_repeated_characters("abccc123") is True


def test_no_repeated_characters():
    assert has_repeated_characters("aB3!xY7") is False


def test_sequential_pattern_detection():
    assert has_sequential_pattern("abcXYZ123") is True


def test_reverse_sequential_pattern_detection():
    assert has_sequential_pattern("zyx987") is True


def test_no_sequential_pattern():
    assert has_sequential_pattern("Qm7!vR2#pL") is False


def test_common_password_is_very_weak():
    result = analyze_password("password")

    assert result["strength"] == "Very Weak"
    assert result["score"] <= 20


def test_strong_password_analysis():
    result = analyze_password(
        "Violet!River#82Moon"
    )

    assert result["score"] >= 70
    assert result["strength"] in ("Strong", "Very Strong")


def test_generated_style_password_analysis():
    result = analyze_password(
        "Q7!vN2@xL9#pR4$z"
    )

    assert result["score"] >= 70
    assert result["entropy_bits"] > 0


def test_invalid_password_type():
    with pytest.raises(TypeError):
        analyze_password(12345)


def test_invalid_entropy_input():
    with pytest.raises(TypeError):
        estimate_entropy(12345)


def test_password_too_long():
    with pytest.raises(ValueError):
        analyze_password("A" * 4097)
