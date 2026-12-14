
import pytest

from services import vault_health_service


@pytest.fixture
def sample_entries():
    return [
        {
            "id": 1,
            "title": "GitHub",
            "password": "password",
        },
        {
            "id": 2,
            "title": "Google",
            "password": "password",
        },
        {
            "id": 3,
            "title": "College Portal",
            "password": "Q7!vN2@xL9#pR4$z",
        },
        {
            "id": 4,
            "title": "Email",
            "password": "welcome",
        },
    ]


def test_reused_password_detection(sample_entries):
    report = vault_health_service.analyze_vault_health(
        sample_entries
    )

    assert report["reused_group_count"] == 1


def test_reused_entry_count(sample_entries):
    report = vault_health_service.analyze_vault_health(
        sample_entries
    )

    assert report["reused_entry_count"] == 2


def test_helper_returns_reused_groups(sample_entries):
    result = vault_health_service.get_reused_password_groups(
        sample_entries
    )

    assert len(result) == 1
    assert result[0]["count"] == 2

    titles = {
        entry["title"]
        for entry in result[0]["entries"]
    }

    assert titles == {"GitHub", "Google"}


def test_password_strength_bands_are_classified_consistently():
    entries = [
        {"id": 10, "title": "Weak", "password": "password"},
        {"id": 11, "title": "Moderate", "password": "Abc123!"},
        {"id": 12, "title": "Strong", "password": "Q7!vN2@xL9#pR4$z"},
    ]

    report = vault_health_service.analyze_vault_health(entries)

    assert report["weak_count"] == 1
    assert report["moderate_count"] == 1
    assert report["strong_count"] == 1
    assert [entry["title"] for entry in report["weak_entries"]] == ["Weak"]
    assert report["health_percentage"] == pytest.approx(33.33, abs=0.01)
