
import pytest

from services import vault_statistics


@pytest.fixture
def sample_entries():
    return [
        {
            "id": 1,
            "title": "GitHub",
            "password": "password",
            "category": "Development",
        },
        {
            "id": 2,
            "title": "Google",
            "password": "Q7!vN2@xL9#pR4$z",
            "category": "Personal",
        },
        {
            "id": 3,
            "title": "College Portal",
            "password": "welcome",
            "category": "Education",
        },
    ]


@pytest.fixture(autouse=True)
def mock_vault_entries(monkeypatch, sample_entries):
    monkeypatch.setattr(
        vault_statistics,
        "get_all_password_entries",
        lambda: sample_entries,
    )


def test_total_entries():
    result = vault_statistics.get_vault_statistics()

    assert result["total_entries"] == 3


def test_total_categories():
    result = vault_statistics.get_vault_statistics()

    assert result["total_categories"] == 3


def test_category_distribution():
    result = vault_statistics.get_category_statistics()

    categories = [
        item["category"]
        for item in result
    ]

    assert categories == [
        "Development",
        "Education",
        "Personal",
    ]


def test_category_counts():
    result = vault_statistics.get_category_statistics()

    assert all(item["count"] == 1 for item in result)


def test_security_summary():
    result = vault_statistics.get_security_summary()

    assert "strong_passwords" in result
    assert "weak_passwords" in result
    assert "health_percentage" in result


def test_security_summary_total():
    result = vault_statistics.get_security_summary()

    assert (
        result["strong_passwords"]
        + result["moderate_passwords"]
        + result["weak_passwords"]
        == 3
    )


def test_health_percentage_range():
    result = vault_statistics.get_vault_statistics()

    assert 0 <= result["health_percentage"] <= 100


def test_empty_vault_statistics(monkeypatch):
    monkeypatch.setattr(
        vault_statistics,
        "get_all_password_entries",
        lambda: [],
    )

    result = vault_statistics.get_vault_statistics()

    assert result["total_entries"] == 0
    assert result["total_categories"] == 0
    assert result["health_percentage"] == 0.0
