import pytest

from services import preferences_service


def test_auto_lock_preference_round_trip(tmp_path, monkeypatch):
    monkeypatch.setattr(preferences_service, "PREFERENCES_PATH", tmp_path / "prefs.json")
    assert preferences_service.get_auto_lock_minutes() == preferences_service.AUTO_LOCK_MINUTES
    assert preferences_service.set_auto_lock_minutes(10) == 10
    assert preferences_service.get_auto_lock_minutes() == 10


@pytest.mark.parametrize("value", [0, -1, 2, 60, True, "5"])
def test_invalid_auto_lock_preference_is_rejected(value):
    with pytest.raises(ValueError):
        preferences_service.set_auto_lock_minutes(value)
