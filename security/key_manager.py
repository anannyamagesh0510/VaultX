
import os

from argon2.low_level import (
    hash_secret_raw,
    Type,
)

from security.encryption import (
    encrypt_data,
    decrypt_data,
)


# =========================================================
# KEY CONFIGURATION
# =========================================================

SALT_LENGTH = 16
KEY_LENGTH = 32

ARGON2_TIME_COST = 3
ARGON2_MEMORY_COST = 65536
ARGON2_PARALLELISM = 2

ARGON2_HASH_TYPE = Type.ID

WRAPPED_KEY_AAD = b"VaultX:WrappedVaultKey:v1"


# =========================================================
# SALT GENERATION
# =========================================================

def generate_salt():

    return os.urandom(SALT_LENGTH)


# =========================================================
# VAULT ENCRYPTION KEY GENERATION
# =========================================================

def generate_vault_key():

    return os.urandom(KEY_LENGTH)


# =========================================================
# MASTER PASSWORD KEY DERIVATION
# =========================================================

def derive_master_key(master_password, salt):

    if not isinstance(master_password, str):
        raise TypeError("Master password must be a string.")

    if not master_password:
        raise ValueError("Master password cannot be empty.")

    if not isinstance(salt, bytes):
        raise TypeError("Salt must be bytes.")

    if len(salt) != SALT_LENGTH:
        raise ValueError("Invalid salt length.")

    password_bytes = master_password.encode("utf-8")

    derived_key = hash_secret_raw(
        secret=password_bytes,
        salt=salt,
        time_cost=ARGON2_TIME_COST,
        memory_cost=ARGON2_MEMORY_COST,
        parallelism=ARGON2_PARALLELISM,
        hash_len=KEY_LENGTH,
        type=ARGON2_HASH_TYPE,
    )

    return derived_key


# =========================================================
# WRAP VAULT ENCRYPTION KEY
# =========================================================

def wrap_vault_key(vault_key, master_key):

    if not isinstance(vault_key, bytes):
        raise TypeError("Vault key must be bytes.")

    if len(vault_key) != KEY_LENGTH:
        raise ValueError("Invalid vault key length.")

    return encrypt_data(
        vault_key,
        master_key,
        associated_data=WRAPPED_KEY_AAD,
    )


# =========================================================
# UNWRAP VAULT ENCRYPTION KEY
# =========================================================

def unwrap_vault_key(wrapped_key, master_key):

    vault_key = decrypt_data(
        wrapped_key,
        master_key,
        associated_data=WRAPPED_KEY_AAD,
    )

    if len(vault_key) != KEY_LENGTH:
        raise ValueError("Invalid recovered vault key.")

    return vault_key
