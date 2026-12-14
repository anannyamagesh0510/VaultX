
import pytest

from security.password_generator import (
    generate_password,
    generate_passphrase_safe_password,
    LOWERCASE,
    UPPERCASE,
    DIGITS,
    SYMBOLS,
)


def test_default_password_length():
    password = generate_password()

    assert len(password) == 16


def test_custom_password_length():
    password = generate_password(length=32)

    assert len(password) == 32


def test_all_character_categories_present():
    password = generate_password(length=32)

    assert any(char in LOWERCASE for char in password)
    assert any(char in UPPERCASE for char in password)
    assert any(char in DIGITS for char in password)
    assert any(char in SYMBOLS for char in password)


def test_uppercase_disabled():
    password = generate_password(
        length=20,
        include_uppercase=False,
    )

    assert not any(char in UPPERCASE for char in password)


def test_lowercase_disabled():
    password = generate_password(
        length=20,
        include_lowercase=False,
    )

    assert not any(char in LOWERCASE for char in password)


def test_numbers_disabled():
    password = generate_password(
        length=20,
        include_numbers=False,
    )

    assert not any(char in DIGITS for char in password)


def test_symbols_disabled():
    password = generate_password(
        length=20,
        include_symbols=False,
    )

    assert not any(char in SYMBOLS for char in password)


def test_no_character_categories_selected():
    with pytest.raises(ValueError):
        generate_password(
            include_uppercase=False,
            include_lowercase=False,
            include_numbers=False,
            include_symbols=False,
        )


def test_password_too_short():
    with pytest.raises(ValueError):
        generate_password(length=7)


def test_password_too_long():
    with pytest.raises(ValueError):
        generate_password(length=257)


def test_invalid_length_type():
    with pytest.raises(TypeError):
        generate_password(length="16")


def test_boolean_length_rejected():
    with pytest.raises(TypeError):
        generate_password(length=True)


def test_invalid_category_option():
    with pytest.raises(TypeError):
        generate_password(include_numbers=1)


def test_length_too_short_for_selected_categories():
    with pytest.raises(ValueError):
        generate_password(
            length=3,
            include_uppercase=True,
            include_lowercase=True,
            include_numbers=True,
            include_symbols=True,
        )


def test_safe_password_helper():
    password = generate_passphrase_safe_password(24)

    assert len(password) == 24
    assert any(char in LOWERCASE for char in password)
    assert any(char in UPPERCASE for char in password)
    assert any(char in DIGITS for char in password)
    assert any(char in SYMBOLS for char in password)
