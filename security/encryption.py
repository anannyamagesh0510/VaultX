
import os

from cryptography.hazmat.primitives.ciphers.aead import AESGCM


# =========================================================
# ENCRYPTION CONFIGURATION
# =========================================================

KEY_SIZE = 32
NONCE_SIZE = 12

FORMAT_VERSION = b"VX1"

AAD_PREFIX = b"VaultX:EncryptedData:v1"


# =========================================================
# KEY VALIDATION
# =========================================================

def _validate_key(key):

    if not isinstance(key, bytes):
        raise TypeError("Encryption key must be bytes.")

    if len(key) != KEY_SIZE:
        raise ValueError("Encryption key must be 32 bytes.")


# =========================================================
# AES-256-GCM ENCRYPTION
# =========================================================

def encrypt_data(data, key, associated_data=None):

    _validate_key(key)

    if not isinstance(data, bytes):
        raise TypeError("Data to encrypt must be bytes.")

    if associated_data is not None:
        if not isinstance(associated_data, bytes):
            raise TypeError("Associated data must be bytes.")

    nonce = os.urandom(NONCE_SIZE)

    aad = AAD_PREFIX + (associated_data or b"")

    aesgcm = AESGCM(key)

    ciphertext = aesgcm.encrypt(
        nonce,
        data,
        aad,
    )

    return FORMAT_VERSION + nonce + ciphertext


# =========================================================
# AES-256-GCM DECRYPTION
# =========================================================

def decrypt_data(encrypted_data, key, associated_data=None):

    _validate_key(key)

    if not isinstance(encrypted_data, bytes):
        raise TypeError("Encrypted data must be bytes.")

    if associated_data is not None:
        if not isinstance(associated_data, bytes):
            raise TypeError("Associated data must be bytes.")

    minimum_length = len(FORMAT_VERSION) + NONCE_SIZE + 16

    if len(encrypted_data) < minimum_length:
        raise ValueError("Invalid encrypted data.")

    version = encrypted_data[:len(FORMAT_VERSION)]

    if version != FORMAT_VERSION:
        raise ValueError("Unsupported encrypted data format.")

    nonce_start = len(FORMAT_VERSION)
    nonce_end = nonce_start + NONCE_SIZE

    nonce = encrypted_data[nonce_start:nonce_end]

    ciphertext = encrypted_data[nonce_end:]

    aad = AAD_PREFIX + (associated_data or b"")

    aesgcm = AESGCM(key)

    return aesgcm.decrypt(
        nonce,
        ciphertext,
        aad,
    )
