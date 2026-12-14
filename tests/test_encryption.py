
import pytest
import os

from cryptography.exceptions import InvalidTag

from security.encryption import (
    encrypt_data,
    decrypt_data,
)

from security.key_manager import (
    generate_salt,
    generate_vault_key,
    derive_master_key,
    wrap_vault_key,
    unwrap_vault_key,
)


# =========================================================
# ENCRYPTION TESTS
# =========================================================

def test_encryption_and_decryption():

    key = generate_vault_key()

    original = b"My confidential VaultX data"

    encrypted = encrypt_data(original, key)

    decrypted = decrypt_data(encrypted, key)

    assert decrypted == original


def test_encryption_produces_different_ciphertexts():

    key = generate_vault_key()

    data = b"VaultX security test"

    encrypted_one = encrypt_data(data, key)
    encrypted_two = encrypt_data(data, key)

    assert encrypted_one != encrypted_two

    assert decrypt_data(encrypted_one, key) == data
    assert decrypt_data(encrypted_two, key) == data


def test_wrong_key_is_rejected():

    key_one = generate_vault_key()
    key_two = generate_vault_key()

    encrypted = encrypt_data(b"Secret data", key_one)

    with pytest.raises(InvalidTag):
        decrypt_data(encrypted, key_two)


def test_tampered_ciphertext_is_rejected():

    key = generate_vault_key()

    encrypted = encrypt_data(b"Secret data", key)

    tampered = bytearray(encrypted)

    tampered[-1] ^= 1

    with pytest.raises(InvalidTag):
        decrypt_data(bytes(tampered), key)


def test_invalid_key_length():

    with pytest.raises(ValueError):
        encrypt_data(b"Test", os.urandom(16))


def test_invalid_encrypted_format():

    key = generate_vault_key()

    with pytest.raises(ValueError):
        decrypt_data(b"INVALID", key)


# =========================================================
# KEY MANAGEMENT TESTS
# =========================================================

def test_salt_generation():

    salt = generate_salt()

    assert len(salt) == 16


def test_vault_key_generation():

    key = generate_vault_key()

    assert len(key) == 32


def test_master_key_derivation():

    salt = generate_salt()

    key_one = derive_master_key("TestMasterPassword123!", salt)

    key_two = derive_master_key("TestMasterPassword123!", salt)

    assert key_one == key_two

    assert len(key_one) == 32


def test_different_salts_produce_different_keys():

    salt_one = generate_salt()
    salt_two = generate_salt()

    key_one = derive_master_key("TestMasterPassword123!", salt_one)

    key_two = derive_master_key("TestMasterPassword123!", salt_two)

    assert key_one != key_two


def test_vault_key_wrapping():

    master_password = "TestMasterPassword123!"

    salt = generate_salt()

    master_key = derive_master_key(master_password, salt)

    vault_key = generate_vault_key()

    wrapped = wrap_vault_key(vault_key, master_key)

    recovered = unwrap_vault_key(wrapped, master_key)

    assert recovered == vault_key


def test_wrong_master_key_cannot_unwrap():

    salt = generate_salt()

    correct_key = derive_master_key(
        "CorrectPassword123!",
        salt,
    )

    wrong_key = derive_master_key(
        "WrongPassword123!",
        salt,
    )

    vault_key = generate_vault_key()

    wrapped = wrap_vault_key(vault_key, correct_key)

    with pytest.raises(InvalidTag):
        unwrap_vault_key(wrapped, wrong_key)
