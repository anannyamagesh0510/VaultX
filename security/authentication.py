
import time

from cryptography.exceptions import InvalidTag
from sqlalchemy.exc import SQLAlchemyError

from database.connection import get_session
from database.models import VaultSettings

from security.key_manager import (
    generate_salt,
    generate_vault_key,
    derive_master_key,
    wrap_vault_key,
    unwrap_vault_key,
)


# =========================================================
# CUSTOM EXCEPTIONS
# =========================================================

class AuthenticationError(Exception):
    pass


class VaultAlreadyExistsError(Exception):
    pass


class VaultNotInitializedError(Exception):
    pass


class AuthenticationRateLimitedError(Exception):
    pass


# =========================================================
# LOGIN PROTECTION
# =========================================================

MAX_MASTER_PASSWORD_LENGTH = 1024
LOCKOUT_START_AFTER = 3
MAX_LOCKOUT_SECONDS = 30

_failed_attempts = 0
_lockout_until = 0.0


def _record_failed_attempt():
    global _failed_attempts, _lockout_until

    _failed_attempts += 1

    if _failed_attempts >= LOCKOUT_START_AFTER:
        exponent = _failed_attempts - LOCKOUT_START_AFTER
        delay = min(2 ** (exponent + 1), MAX_LOCKOUT_SECONDS)
        _lockout_until = time.monotonic() + delay


def _reset_login_protection():
    """Reset login protection. Intended for automated tests."""
    global _failed_attempts, _lockout_until

    _failed_attempts = 0
    _lockout_until = 0.0


def get_login_lockout_remaining():
    remaining = _lockout_until - time.monotonic()
    return max(0.0, remaining)


# =========================================================
# MASTER PASSWORD VALIDATION
# =========================================================

def validate_master_password(master_password):
    if not isinstance(master_password, str):
        raise TypeError("Master password must be a string.")

    if len(master_password) < 12:
        raise ValueError(
            "Master password must contain at least 12 characters."
        )

    if len(master_password) > MAX_MASTER_PASSWORD_LENGTH:
        raise ValueError("Master password is too long.")

    if not master_password.strip():
        raise ValueError("Master password cannot be empty.")


# =========================================================
# VAULT STATUS
# =========================================================

def is_vault_initialized():
    session = get_session()

    try:
        vault = (
            session.query(VaultSettings)
            .filter_by(id=1)
            .first()
        )

        return vault is not None

    finally:
        session.close()


# =========================================================
# CREATE VAULT
# =========================================================

def create_vault(master_password):
    validate_master_password(master_password)

    session = get_session()

    try:
        existing_vault = (
            session.query(VaultSettings)
            .filter_by(id=1)
            .first()
        )

        if existing_vault:
            raise VaultAlreadyExistsError(
                "A VaultX vault already exists."
            )

        salt = generate_salt()

        master_key = derive_master_key(
            master_password,
            salt,
        )

        vault_key = generate_vault_key()

        wrapped_key = wrap_vault_key(
            vault_key,
            master_key,
        )

        vault_settings = VaultSettings(
            id=1,
            salt=salt,
            verification_token=wrapped_key,
        )

        session.add(vault_settings)
        session.commit()

        _reset_login_protection()

        return vault_key

    except Exception:
        session.rollback()
        raise

    finally:
        session.close()


# =========================================================
# UNLOCK VAULT
# =========================================================

def unlock_vault(master_password):
    validate_master_password(master_password)

    remaining = get_login_lockout_remaining()

    if remaining > 0:
        raise AuthenticationRateLimitedError(
            f"Too many incorrect attempts. "
            f"Try again in {remaining:.1f} seconds."
        )

    session = get_session()

    try:
        vault = (
            session.query(VaultSettings)
            .filter_by(id=1)
            .first()
        )

        if vault is None:
            raise VaultNotInitializedError(
                "No VaultX vault has been initialized."
            )

        master_key = derive_master_key(
            master_password,
            vault.salt,
        )

        vault_key = unwrap_vault_key(
            vault.verification_token,
            master_key,
        )

        _reset_login_protection()

        return vault_key

    except InvalidTag:
        _record_failed_attempt()

        raise AuthenticationError(
            "Incorrect master password or invalid vault data."
        ) from None

    finally:
        session.close()
