
import tkinter as tk
import pytest

from utils import clipboard_manager


class FakeRoot:

    def __init__(self):
        self.clipboard_content = ""
        self.callbacks = {}
        self.next_id = 1

    def clipboard_clear(self):
        self.clipboard_content = ""

    def clipboard_append(self, value):
        self.clipboard_content = value

    def clipboard_get(self):
        if not self.clipboard_content:
            raise tk.TclError("Clipboard is empty.")

        return self.clipboard_content

    def update_idletasks(self):
        pass

    def after(self, delay, callback):
        callback_id = self.next_id
        self.next_id += 1

        self.callbacks[callback_id] = callback

        return callback_id

    def after_cancel(self, callback_id):
        self.callbacks.pop(callback_id, None)


@pytest.fixture(autouse=True)
def reset_manager():
    clipboard_manager._active_token += 1
    clipboard_manager._active_after_id = None
    yield
    clipboard_manager._active_token += 1
    clipboard_manager._active_after_id = None


def test_copy_to_clipboard():
    root = FakeRoot()

    clipboard_manager.copy_to_clipboard(
        root,
        "Example-Secret-123!",
    )

    assert root.clipboard_content == "Example-Secret-123!"


def test_copy_returns_timer_id():
    root = FakeRoot()

    timer_id = clipboard_manager.copy_to_clipboard(
        root,
        "Example-Secret-123!",
    )

    assert timer_id in root.callbacks


def test_manual_clear():
    root = FakeRoot()

    clipboard_manager.copy_to_clipboard(
        root,
        "Example-Secret-123!",
    )

    result = clipboard_manager.clear_clipboard(root)

    assert result is True
    assert root.clipboard_content == ""


def test_automatic_clear():
    root = FakeRoot()

    timer_id = clipboard_manager.copy_to_clipboard(
        root,
        "Example-Secret-123!",
    )

    root.callbacks[timer_id]()

    assert root.clipboard_content == ""


def test_does_not_clear_changed_clipboard():
    root = FakeRoot()

    timer_id = clipboard_manager.copy_to_clipboard(
        root,
        "First-Secret-123!",
    )

    root.clipboard_content = "Different clipboard content"

    root.callbacks[timer_id]()

    assert root.clipboard_content == "Different clipboard content"


def test_old_timer_does_not_clear_new_secret():
    root = FakeRoot()

    old_timer = clipboard_manager.copy_to_clipboard(
        root,
        "First-Secret-123!",
    )

    old_callback = root.callbacks[old_timer]

    new_timer = clipboard_manager.copy_to_clipboard(
        root,
        "Second-Secret-456!",
    )

    old_callback()

    assert root.clipboard_content == "Second-Secret-456!"
    assert new_timer in root.callbacks


def test_empty_secret_rejected():
    root = FakeRoot()

    with pytest.raises(ValueError):
        clipboard_manager.copy_to_clipboard(root, "")


def test_invalid_timeout_rejected():
    root = FakeRoot()

    with pytest.raises(ValueError):
        clipboard_manager.copy_to_clipboard(
            root,
            "Example-Secret-123!",
            timeout_ms=0,
        )
