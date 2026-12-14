
import time
import threading

from config import AUTO_LOCK_MINUTES
from security.authentication import unlock_vault
from services.preferences_service import get_auto_lock_minutes, PREFERENCES_PATH


# =========================================================
# CUSTOM EXCEPTION
# =========================================================

class SessionLockedError(Exception):
    pass


# =========================================================
# SESSION STATE
# =========================================================

_vault_key = None
_last_activity = None

_session_lock = threading.RLock()


# =========================================================
# SESSION STATUS
# =========================================================

def is_session_unlocked():
    with _session_lock:
        return _vault_key is not None


# =========================================================
# UNLOCK SESSION
# =========================================================

def unlock_session(master_password):
    global _vault_key, _last_activity

    recovered_key = unlock_vault(master_password)

    with _session_lock:
        lock_session()

        _vault_key = bytearray(recovered_key)
        _last_activity = time.monotonic()

    return True


# =========================================================
# GET VAULT KEY
# =========================================================

def get_vault_key():
    global _last_activity

    with _session_lock:
        if _vault_key is None:
            raise SessionLockedError(
                "Vault is locked. Unlock it first."
            )

        _last_activity = time.monotonic()

        # Return a bytes copy for cryptographic operations.
        return bytes(_vault_key)


# =========================================================
# UPDATE ACTIVITY
# =========================================================

def touch_session():
    global _last_activity

    with _session_lock:
        if _vault_key is None:
            raise SessionLockedError(
                "Vault is locked."
            )

        _last_activity = time.monotonic()


# =========================================================
# LOCK SESSION
# =========================================================

def lock_session():
    global _vault_key, _last_activity

    with _session_lock:
        if _vault_key is not None:
            for index in range(len(_vault_key)):
                _vault_key[index] = 0

        _vault_key = None
        _last_activity = None


# =========================================================
# AUTOMATIC LOCK
# =========================================================

def auto_lock_if_idle():
    with _session_lock:
        if _vault_key is None or _last_activity is None:
            return False

        timeout_minutes = AUTO_LOCK_MINUTES
        try:
            if PREFERENCES_PATH.exists():
                timeout_minutes = get_auto_lock_minutes()
        except Exception:
            pass
        timeout_seconds = timeout_minutes * 60

        idle_seconds = (
            time.monotonic() - _last_activity
        )

        if idle_seconds >= timeout_seconds:
            lock_session()
            return True

        return False


# =========================================================
# SESSION ACTIVITY INFORMATION
# =========================================================

def get_idle_seconds():
    with _session_lock:
        if _vault_key is None or _last_activity is None:
            return None

        return max(
            0.0,
            time.monotonic() - _last_activity,
        )
