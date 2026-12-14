
from datetime import datetime, timezone

from sqlalchemy import Column, Integer, LargeBinary, DateTime

from database.connection import Base


class VaultSettings(Base):
    __tablename__ = "vault_settings"

    id = Column(
        Integer,
        primary_key=True,
        default=1,
    )

    salt = Column(
        LargeBinary,
        nullable=False,
    )

    verification_token = Column(
        LargeBinary,
        nullable=False,
    )

    created_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )


class PasswordEntry(Base):
    __tablename__ = "password_entries"

    id = Column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    encrypted_data = Column(
        LargeBinary,
        nullable=False,
    )

    created_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    updated_at = Column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
