
import tkinter as tk


DEFAULT_TIMEOUT_MS = 30_000
MAX_TIMEOUT_MS = 300_000

_active_token = 0
_active_after_id = None


# =========================================================
# VALIDATION
# =========================================================

def _validate_clipboard_input(root, secret, timeout_ms):
    if root is None:
        raise ValueError("A Tkinter root window is required.")

    if not isinstance(secret, str):
        raise TypeError("Clipboard content must be a string.")

    if not secret:
        raise ValueError("Clipboard content cannot be empty.")

    if not isinstance(timeout_ms, int) or isinstance(timeout_ms, bool):
        raise TypeError("Timeout must be an integer.")

    if timeout_ms <= 0 or timeout_ms > MAX_TIMEOUT_MS:
        raise ValueError(
            f"Timeout must be between 1 and {MAX_TIMEOUT_MS} milliseconds."
        )


# =========================================================
# CLIPBOARD CLEARING
# =========================================================

def _clear_if_unchanged(root, secret, token):
    global _active_after_id

    if token != _active_token:
        return False

    try:
        current_content = root.clipboard_get()

        # Never clear content copied by another application/user.
        if current_content != secret:
            _active_after_id = None
            return False

        root.clipboard_clear()
        root.update_idletasks()

        _active_after_id = None
        return True

    except tk.TclError:
        _active_after_id = None
        return False


# =========================================================
# COPY SECRET
# =========================================================

def copy_to_clipboard(
    root,
    secret,
    timeout_ms=DEFAULT_TIMEOUT_MS,
):
    global _active_token, _active_after_id

    _validate_clipboard_input(root, secret, timeout_ms)

    # Invalidate an older scheduled clearing operation.
    _active_token += 1
    token = _active_token

    if _active_after_id is not None:
        try:
            root.after_cancel(_active_after_id)
        except tk.TclError:
            pass

        _active_after_id = None

    try:
        root.clipboard_clear()
        root.clipboard_append(secret)
        root.update_idletasks()

        _active_after_id = root.after(
            timeout_ms,
            lambda: _clear_if_unchanged(
                root,
                secret,
                token,
            ),
        )

        return _active_after_id

    except tk.TclError:
        _active_after_id = None
        raise RuntimeError(
            "Unable to access the system clipboard."
        ) from None


# =========================================================
# MANUAL CLEAR
# =========================================================

def clear_clipboard(root):
    global _active_token, _active_after_id

    if root is None:
        raise ValueError("A Tkinter root window is required.")

    # Invalidate any previous timer.
    _active_token += 1

    if _active_after_id is not None:
        try:
            root.after_cancel(_active_after_id)
        except tk.TclError:
            pass

        _active_after_id = None

    try:
        root.clipboard_clear()
        root.update_idletasks()
        return True

    except tk.TclError:
        return False


# =========================================================
# CLIPBOARD STATUS
# =========================================================

def is_clipboard_manager_active():
    return _active_after_id is not None
