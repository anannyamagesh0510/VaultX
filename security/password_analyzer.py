
import math
import string


# =========================================================
# CONSTANTS
# =========================================================

COMMON_PASSWORDS = {
    "password",
    "password123",
    "123456",
    "12345678",
    "123456789",
    "1234567890",
    "qwerty",
    "qwerty123",
    "admin",
    "admin123",
    "letmein",
    "welcome",
    "iloveyou",
    "abc123",
    "passw0rd",
    "changeme",
    "dragon",
    "monkey",
    "football",
    "sunshine",
    "login",
    "master",
    "secret",
    "test123",
}

MAX_PASSWORD_LENGTH = 4096

LOWERCASE = string.ascii_lowercase
UPPERCASE = string.ascii_uppercase
DIGITS = string.digits
SYMBOLS = "!@#$%^&*()-_=+[]{};:,.?/"


# =========================================================
# INPUT VALIDATION
# =========================================================

def _validate_password(password):
    if not isinstance(password, str):
        raise TypeError("Password must be a string.")

    if len(password) > MAX_PASSWORD_LENGTH:
        raise ValueError("Password is too long.")


# =========================================================
# CHARACTER POOL ESTIMATION
# =========================================================

def estimate_character_pool(password):
    """
    Estimate the possible character pool based on
    the character categories present.
    """
    pool_size = 0

    if any(char in LOWERCASE for char in password):
        pool_size += len(LOWERCASE)

    if any(char in UPPERCASE for char in password):
        pool_size += len(UPPERCASE)

    if any(char in DIGITS for char in password):
        pool_size += len(DIGITS)

    if any(char in SYMBOLS for char in password):
        pool_size += len(SYMBOLS)

    if any(
        not char.isascii() and char.isprintable()
        for char in password
    ):
        pool_size += 100

    return pool_size


# =========================================================
# ENTROPY ESTIMATION
# =========================================================

def estimate_entropy(password):
    _validate_password(password)

    if not password:
        return 0.0

    pool_size = estimate_character_pool(password)

    if pool_size <= 1:
        return 0.0

    return len(password) * math.log2(pool_size)


# =========================================================
# COMMON PASSWORD CHECK
# =========================================================

def is_common_password(password):
    _validate_password(password)

    return password.casefold() in COMMON_PASSWORDS


# =========================================================
# PATTERN DETECTION
# =========================================================

def has_repeated_characters(password):
    if len(password) < 3:
        return False

    return any(
        password[index] == password[index + 1] == password[index + 2]
        for index in range(len(password) - 2)
    )


def has_sequential_pattern(password):
    if len(password) < 3:
        return False

    normalized = password.casefold()

    sequences = (
        string.ascii_lowercase,
        string.digits,
        "abcdefghijklmnopqrstuvwxyz",
        "0123456789",
    )

    for sequence in sequences:
        for index in range(len(sequence) - 2):
            pattern = sequence[index:index + 3]

            if pattern in normalized:
                return True

            if pattern[::-1] in normalized:
                return True

    return False


# =========================================================
# PASSWORD STRENGTH ANALYSIS
# =========================================================

def analyze_password(password):
    _validate_password(password)

    if not password:
        return {
            "score": 0,
            "strength": "Very Weak",
            "entropy_bits": 0.0,
            "character_pool": 0,
            "length": 0,
            "checks": {
                "minimum_length": False,
                "uppercase": False,
                "lowercase": False,
                "numbers": False,
                "symbols": False,
                "not_common": False,
                "no_repeated_characters": False,
                "no_sequential_patterns": False,
            },
            "suggestions": [
                "Enter a password to analyze."
            ],
        }

    pool_size = estimate_character_pool(password)
    entropy = estimate_entropy(password)

    checks = {
        "minimum_length": len(password) >= 12,
        "uppercase": any(char in UPPERCASE for char in password),
        "lowercase": any(char in LOWERCASE for char in password),
        "numbers": any(char in DIGITS for char in password),
        "symbols": any(char in SYMBOLS for char in password),
        "not_common": not is_common_password(password),
        "no_repeated_characters": not has_repeated_characters(password),
        "no_sequential_patterns": not has_sequential_pattern(password),
    }

    suggestions = []

    if len(password) < 12:
        suggestions.append("Use at least 12 characters.")

    if len(password) < 16:
        suggestions.append("Consider using 16 or more characters.")

    if not checks["uppercase"]:
        suggestions.append("Add uppercase letters.")

    if not checks["lowercase"]:
        suggestions.append("Add lowercase letters.")

    if not checks["numbers"]:
        suggestions.append("Add numbers.")

    if not checks["symbols"]:
        suggestions.append("Add symbols.")

    if not checks["not_common"]:
        suggestions.append("Avoid commonly used passwords.")

    if not checks["no_repeated_characters"]:
        suggestions.append("Avoid repeating the same character.")

    if not checks["no_sequential_patterns"]:
        suggestions.append("Avoid predictable sequences.")

    # Basic score based on checks and estimated entropy.
    score = 0

    score += 20 if checks["minimum_length"] else 0
    score += 10 if checks["uppercase"] else 0
    score += 10 if checks["lowercase"] else 0
    score += 10 if checks["numbers"] else 0
    score += 10 if checks["symbols"] else 0
    score += 15 if checks["not_common"] else 0
    score += 10 if checks["no_repeated_characters"] else 0
    score += 10 if checks["no_sequential_patterns"] else 0

    if entropy >= 60:
        score += 5

    score = min(score, 100)

    # Common passwords are always classified as very weak.
    if not checks["not_common"]:
        score = min(score, 20)

    if score < 30:
        strength = "Very Weak"
    elif score < 50:
        strength = "Weak"
    elif score < 70:
        strength = "Moderate"
    elif score < 90:
        strength = "Strong"
    else:
        strength = "Very Strong"

    return {
        "score": score,
        "strength": strength,
        "entropy_bits": round(entropy, 2),
        "character_pool": pool_size,
        "length": len(password),
        "checks": checks,
        "suggestions": suggestions,
    }
