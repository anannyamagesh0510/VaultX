
import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database.connection import Base
from database.models import VaultSettings

from security import authentication


# =========================================================
# TEST DATABASE FIXTURE
# =========================================================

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
    )

    monkeypatch.setattr(
        authentication,
        "get_session",
        TestingSession,
    )

    yield TestingSession

    Base.metadata.drop_all(bind=engine)
    engine.dispose()


# =========================================================
# VAULT CREATION TESTS
# =========================================================

def test_create_vault(test_database):

    vault_key = authentication.create_vault(
        "StrongMasterPassword123!"
    )

    assert isinstance(vault_key, bytes)
    assert len(vault_key) == 32

    assert authentication.is_vault_initialized()


def test_vault_stores_salt_and_wrapped_key(test_database):

    authentication.create_vault(
        "StrongMasterPassword123!"
    )

    session = test_database()

    try:

        vault = session.query(VaultSettings).first()

        assert vault is not None
        assert len(vault.salt) == 16
        assert len(vault.verification_token) > 32

    finally:
        session.close()


def test_duplicate_vault_creation_rejected(test_database):

    authentication.create_vault(
        "StrongMasterPassword123!"
    )

    with pytest.raises(
        authentication.VaultAlreadyExistsError
    ):

        authentication.create_vault(
            "AnotherMasterPassword123!"
        )


# =========================================================
# VAULT UNLOCK TESTS
# =========================================================

def test_unlock_vault(test_database):

    original_key = authentication.create_vault(
        "StrongMasterPassword123!"
    )

    recovered_key = authentication.unlock_vault(
        "StrongMasterPassword123!"
    )

    assert recovered_key == original_key


def test_wrong_password_rejected(test_database):

    authentication.create_vault(
        "StrongMasterPassword123!"
    )

    with pytest.raises(
        authentication.AuthenticationError
    ):

        authentication.unlock_vault(
            "IncorrectMasterPassword123!"
        )


def test_unlock_without_vault(test_database):

    with pytest.raises(
        authentication.VaultNotInitializedError
    ):

        authentication.unlock_vault(
            "StrongMasterPassword123!"
        )


# =========================================================
# MASTER PASSWORD VALIDATION
# =========================================================

def test_short_master_password_rejected():

    with pytest.raises(ValueError):

        authentication.validate_master_password(
            "short"
        )


def test_empty_master_password_rejected():

    with pytest.raises(ValueError):

        authentication.validate_master_password(
            "            "
        )


def test_non_string_master_password_rejected():

    with pytest.raises(TypeError):

        authentication.validate_master_password(
            123456789012
        )
