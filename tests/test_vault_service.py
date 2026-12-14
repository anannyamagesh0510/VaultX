
import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database.connection import Base
from database.models import PasswordEntry
from services import vault_service


TEST_KEY = b"V" * 32


@pytest.fixture
def test_database(monkeypatch):
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    Base.metadata.create_all(bind=engine)

    TestingSession = sessionmaker(
        bind=engine,
        autoflush=False,
        autocommit=False,
        expire_on_commit=False,
    )

    monkeypatch.setattr(
        vault_service,
        "get_session",
        TestingSession,
    )

    monkeypatch.setattr(
        vault_service,
        "get_vault_key",
        lambda: TEST_KEY,
    )

    yield TestingSession

    Base.metadata.drop_all(bind=engine)
    engine.dispose()


@pytest.fixture
def sample_entry(test_database):
    return vault_service.add_password_entry(
        title="GitHub",
        website="https://github.com",
        username="student@example.com",
        password="Example-Password-123!",
        notes="Developer account",
        category="Development",
    )


def test_add_password_entry(sample_entry):
    assert sample_entry["id"] > 0
    assert sample_entry["title"] == "GitHub"
    assert sample_entry["username"] == "student@example.com"
    assert sample_entry["password"] == "Example-Password-123!"
    assert sample_entry["category"] == "Development"


def test_password_is_not_stored_as_plaintext(
    test_database,
    sample_entry,
):
    session = test_database()

    try:
        stored = (
            session.query(PasswordEntry)
            .filter_by(id=sample_entry["id"])
            .first()
        )

        assert b"Example-Password-123!" not in stored.encrypted_data
        assert b"student@example.com" not in stored.encrypted_data
        assert b"GitHub" not in stored.encrypted_data

    finally:
        session.close()


def test_get_password_entry(sample_entry):
    result = vault_service.get_password_entry(
        sample_entry["id"]
    )

    assert result["title"] == "GitHub"
    assert result["password"] == "Example-Password-123!"


def test_get_missing_password_entry(test_database):
    result = vault_service.get_password_entry(999)

    assert result is None


def test_get_all_password_entries(
    test_database,
    sample_entry,
):
    vault_service.add_password_entry(
        title="Google",
        website="https://google.com",
        username="user@example.com",
        password="Another-Password-123!",
    )

    entries = vault_service.get_all_password_entries()

    assert len(entries) == 2


def test_update_password_entry(sample_entry):
    result = vault_service.update_password_entry(
        entry_id=sample_entry["id"],
        title="Updated GitHub",
        website="https://github.com",
        username="newuser@example.com",
        password="New-Password-456!",
        notes="Updated notes",
        category="Development",
    )

    assert result["title"] == "Updated GitHub"
    assert result["username"] == "newuser@example.com"
    assert result["password"] == "New-Password-456!"


def test_update_missing_entry(test_database):
    result = vault_service.update_password_entry(
        entry_id=999,
        title="Missing",
        website="",
        username="user",
        password="Some-Password-123!",
    )

    assert result is None


def test_delete_password_entry(
    test_database,
    sample_entry,
):
    result = vault_service.delete_password_entry(
        sample_entry["id"]
    )

    assert result is True

    assert (
        vault_service.get_password_entry(sample_entry["id"])
        is None
    )


def test_delete_missing_entry(test_database):
    result = vault_service.delete_password_entry(999)

    assert result is False


def test_search_password_entries(
    test_database,
    sample_entry,
):
    results = vault_service.search_password_entries(
        "github"
    )

    assert len(results) == 1
    assert results[0]["title"] == "GitHub"


def test_search_does_not_search_password(
    test_database,
    sample_entry,
):
    results = vault_service.search_password_entries(
        "Example-Password-123!"
    )

    assert results == []


def test_empty_search_returns_all(
    test_database,
    sample_entry,
):
    results = vault_service.search_password_entries("")

    assert len(results) == 1


def test_get_categories(
    test_database,
    sample_entry,
):
    vault_service.add_password_entry(
        title="Google",
        website="https://google.com",
        username="user",
        password="Google-Password-123!",
        category="Personal",
    )

    categories = vault_service.get_all_categories()

    assert categories == ["Development", "Personal"]


def test_get_entry_count(
    test_database,
    sample_entry,
):
    assert vault_service.get_password_entry_count() == 1


def test_empty_title_rejected(test_database):
    with pytest.raises(ValueError):
        vault_service.add_password_entry(
            title="",
            website="",
            username="user",
            password="Valid-Password-123!",
        )


def test_empty_password_rejected(test_database):
    with pytest.raises(ValueError):
        vault_service.add_password_entry(
            title="GitHub",
            website="",
            username="user",
            password="",
        )


def test_invalid_entry_id_rejected(test_database):
    with pytest.raises(ValueError):
        vault_service.get_password_entry(-1)


def test_invalid_search_query_rejected(test_database):
    with pytest.raises(TypeError):
        vault_service.search_password_entries(123)
