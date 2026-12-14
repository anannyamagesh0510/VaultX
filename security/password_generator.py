
import secrets
import string


# =========================================================
# CHARACTER SETS
# =========================================================

LOWERCASE = string.ascii_lowercase
UPPERCASE = string.ascii_uppercase
DIGITS = string.digits
SYMBOLS = "!@#$%^&*()-_=+[]{};:,.?/"

MIN_PASSWORD_LENGTH = 8
MAX_PASSWORD_LENGTH = 256


# =========================================================
# PASSWORD GENERATION
# =========================================================

def generate_password(
    length=16,
    include_uppercase=True,
    include_lowercase=True,
    include_numbers=True,
    include_symbols=True,
):
    if not isinstance(length, int) or isinstance(length, bool):
        raise TypeError("Password length must be an integer.")

    if length < MIN_PASSWORD_LENGTH:
        raise ValueError(
            f"Password length must be at least {MIN_PASSWORD_LENGTH}."
        )

    if length > MAX_PASSWORD_LENGTH:
        raise ValueError(
            f"Password length cannot exceed {MAX_PASSWORD_LENGTH}."
        )

    options = {
        "uppercase": include_uppercase,
        "lowercase": include_lowercase,
        "numbers": include_numbers,
        "symbols": include_symbols,
    }

    if not all(isinstance(value, bool) for value in options.values()):
        raise TypeError("Character options must be boolean values.")

    character_sets = []

    if include_uppercase:
        character_sets.append(UPPERCASE)

    if include_lowercase:
        character_sets.append(LOWERCASE)

    if include_numbers:
        character_sets.append(DIGITS)

    if include_symbols:
        character_sets.append(SYMBOLS)

    if not character_sets:
        raise ValueError(
            "Select at least one character category."
        )

    if length < len(character_sets):
        raise ValueError(
            "Password length is too short for the selected categories."
        )

    # Guarantee at least one character from each selected category.
    password_characters = [
        secrets.choice(character_set)
        for character_set in character_sets
    ]

    # Combine all enabled character sets.
    combined_characters = "".join(character_sets)

    remaining_length = length - len(password_characters)

    for _ in range(remaining_length):
        password_characters.append(
            secrets.choice(combined_characters)
        )

    # Cryptographically secure shuffle.
    secrets.SystemRandom().shuffle(password_characters)

    return "".join(password_characters)


# =========================================================
# CONVENIENCE FUNCTION
# =========================================================

def generate_passphrase_safe_password(length=24):
    """
    Generate a password using lowercase, uppercase,
    digits and symbols.
    """
    return generate_password(
        length=length,
        include_uppercase=True,
        include_lowercase=True,
        include_numbers=True,
        include_symbols=True,
    )
