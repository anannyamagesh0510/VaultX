
import pytest

from security import session_manager


@pytest.fixture(autouse=True)
def reset_session():
    session_manager.lock_session()
    yield
    session_manager.lock_session()


def test_session_starts_locked():
    assert session_manager.is_session_unlocked() is False


def test_unlock_session(monkeypatch):
    fake_key = b"A" * 32

    monkeypatch.setattr(
        session_manager,
        "unlock_vault",
        lambda password: fake_key,
    )

    result = session_manager.unlock_session(
        "correct test password"
    )

    assert result is True
    assert session_manager.is_session_unlocked() is True


def test_get_vault_key(monkeypatch):
    fake_key = b"B" * 32

    monkeypatch.setattr(
        session_manager,
        "unlock_vault",
        lambda password: fake_key,
    )

    session_manager.unlock_session("test password")

    recovered_key = session_manager.get_vault_key()

    assert recovered_key == fake_key
    assert isinstance(recovered_key, bytes)


def test_get_key_when_locked_raises_error():
    with pytest.raises(session_manager.SessionLockedError):
        session_manager.get_vault_key()


def test_lock_session(monkeypatch):
    monkeypatch.setattr(
        session_manager,
        "unlock_vault",
        lambda password: b"C" * 32,
    )

    session_manager.unlock_session("test password")

    session_manager.lock_session()

    assert session_manager.is_session_unlocked() is False


def test_auto_lock_after_timeout(monkeypatch):
    fake_time = [100.0]

    monkeypatch.setattr(
        session_manager,
        "unlock_vault",
        lambda password: b"D" * 32,
    )

    monkeypatch.setattr(
        session_manager.time,
        "monotonic",
        lambda: fake_time[0],
    )

    monkeypatch.setattr(
        session_manager,
        "AUTO_LOCK_MINUTES",
        1,
    )

    session_manager.unlock_session("test password")

    fake_time[0] = 161.0

    result = session_manager.auto_lock_if_idle()

    assert result is True
    assert session_manager.is_session_unlocked() is False


def test_auto_lock_does_not_lock_active_session(monkeypatch):
    fake_time = [100.0]

    monkeypatch.setattr(
        session_manager,
        "unlock_vault",
        lambda password: b"E" * 32,
    )

    monkeypatch.setattr(
        session_manager.time,
        "monotonic",
        lambda: fake_time[0],
    )

    monkeypatch.setattr(
        session_manager,
        "AUTO_LOCK_MINUTES",
        5,
    )

    session_manager.unlock_session("test password")

    fake_time[0] = 120.0

    assert session_manager.auto_lock_if_idle() is False
    assert session_manager.is_session_unlocked() is True
