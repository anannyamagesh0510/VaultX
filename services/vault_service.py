
import json

from database.connection import get_session
from database.models import PasswordEntry

from security.encryption import encrypt_data, decrypt_data
from security.session_manager import get_vault_key


# =========================================================
# CONSTANTS
# =========================================================

ENTRY_AAD_PREFIX = b"VaultX:PasswordEntry:v1:"

DEFAULT_CATEGORY = "General"

MAX_TITLE_LENGTH = 150
MAX_WEBSITE_LENGTH = 500
MAX_USERNAME_LENGTH = 254
MAX_PASSWORD_LENGTH = 4096
MAX_NOTES_LENGTH = 5000
MAX_CATEGORY_LENGTH = 80


# =========================================================
# VALIDATION
# =========================================================

def _validate_text(value, field_name, max_length, required=False):
    if not isinstance(value, str):
        raise TypeError(f"{field_name} must be a string.")

    if required and not value.strip():
        raise ValueError(f"{field_name} cannot be empty.")

    if len(value) > max_length:
        raise ValueError(
            f"{field_name} cannot exceed {max_length} characters."
        )


def _validate_entry_data(
    title,
    website,
    username,
    password,
    notes,
    category,
):
    _validate_text(title, "Title", MAX_TITLE_LENGTH, required=True)
    _validate_text(website, "Website", MAX_WEBSITE_LENGTH)
    _validate_text(username, "Username", MAX_USERNAME_LENGTH)
    _validate_text(password, "Password", MAX_PASSWORD_LENGTH, required=True)
    _validate_text(notes, "Notes", MAX_NOTES_LENGTH)
    _validate_text(category, "Category", MAX_CATEGORY_LENGTH, required=True)


def _validate_entry_id(entry_id):
    if not isinstance(entry_id, int) or isinstance(entry_id, bool):
        raise TypeError("Entry ID must be an integer.")

    if entry_id <= 0:
        raise ValueError("Entry ID must be positive.")


# =========================================================
# ENCRYPTION HELPERS
# =========================================================

def _entry_associated_data(entry_id):
    return ENTRY_AAD_PREFIX + str(entry_id).encode("ascii")


def _serialize_entry(
    title,
    website,
    username,
    password,
    notes,
    category,
):
    entry_data = {
        "title": title,
        "website": website,
        "username": username,
        "password": password,
        "notes": notes,
        "category": category,
    }

    return json.dumps(
        entry_data,
        ensure_ascii=False,
        separators=(",", ":"),
    ).encode("utf-8")


def _encrypt_entry(entry_id, entry_data, vault_key):
    plaintext = _serialize_entry(
        title=entry_data["title"],
        website=entry_data["website"],
        username=entry_data["username"],
        password=entry_data["password"],
        notes=entry_data["notes"],
        category=entry_data["category"],
    )

    return encrypt_data(
        plaintext,
        vault_key,
        associated_data=_entry_associated_data(entry_id),
    )


def _decrypt_entry(entry, vault_key):
    plaintext = decrypt_data(
        entry.encrypted_data,
        vault_key,
        associated_data=_entry_associated_data(entry.id),
    )

    data = json.loads(plaintext.decode("utf-8"))

    required_fields = {
        "title",
        "website",
        "username",
        "password",
        "notes",
        "category",
    }

    if not isinstance(data, dict) or not required_fields.issubset(data):
        raise ValueError("Invalid password entry data.")

    return {
        "id": entry.id,
        "title": data["title"],
        "website": data["website"],
        "username": data["username"],
        "password": data["password"],
        "notes": data["notes"],
        "category": data["category"],
        "created_at": entry.created_at,
        "updated_at": entry.updated_at,
    }


# =========================================================
# ADD PASSWORD ENTRY
# =========================================================

def add_password_entry(
    title,
    website,
    username,
    password,
    notes="",
    category=DEFAULT_CATEGORY,
):
    _validate_entry_data(
        title,
        website,
        username,
        password,
        notes,
        category,
    )

    vault_key = get_vault_key()
    session = get_session()

    try:
        entry = PasswordEntry(encrypted_data=b"\x00")

        session.add(entry)
        session.flush()

        entry.encrypted_data = _encrypt_entry(
            entry.id,
            {
                "title": title,
                "website": website,
                "username": username,
                "password": password,
                "notes": notes,
                "category": category,
            },
            vault_key,
        )

        session.commit()
        session.refresh(entry)

        return _decrypt_entry(entry, vault_key)

    except Exception:
        session.rollback()
        raise

    finally:
        session.close()


# =========================================================
# GET ONE PASSWORD ENTRY
# =========================================================

def get_password_entry(entry_id):
    _validate_entry_id(entry_id)

    vault_key = get_vault_key()
    session = get_session()

    try:
        entry = (
            session.query(PasswordEntry)
            .filter_by(id=entry_id)
            .first()
        )

        if entry is None:
            return None

        return _decrypt_entry(entry, vault_key)

    finally:
        session.close()


# =========================================================
# GET ALL PASSWORD ENTRIES
# =========================================================

def get_all_password_entries():
    vault_key = get_vault_key()
    session = get_session()

    try:
        entries = (
            session.query(PasswordEntry)
            .order_by(PasswordEntry.updated_at.desc())
            .all()
        )

        return [
            _decrypt_entry(entry, vault_key)
            for entry in entries
        ]

    finally:
        session.close()


# =========================================================
# UPDATE PASSWORD ENTRY
# =========================================================

def update_password_entry(
    entry_id,
    title,
    website,
    username,
    password,
    notes="",
    category=DEFAULT_CATEGORY,
):
    _validate_entry_id(entry_id)

    _validate_entry_data(
        title,
        website,
        username,
        password,
        notes,
        category,
    )

    vault_key = get_vault_key()
    session = get_session()

    try:
        entry = (
            session.query(PasswordEntry)
            .filter_by(id=entry_id)
            .first()
        )

        if entry is None:
            return None

        entry.encrypted_data = _encrypt_entry(
            entry.id,
            {
                "title": title,
                "website": website,
                "username": username,
                "password": password,
                "notes": notes,
                "category": category,
            },
            vault_key,
        )

        session.commit()
        session.refresh(entry)

        return _decrypt_entry(entry, vault_key)

    except Exception:
        session.rollback()
        raise

    finally:
        session.close()


# =========================================================
# DELETE PASSWORD ENTRY
# =========================================================

def delete_password_entry(entry_id):
    _validate_entry_id(entry_id)

    # Require an unlocked vault before deletion.
    get_vault_key()

    session = get_session()

    try:
        entry = (
            session.query(PasswordEntry)
            .filter_by(id=entry_id)
            .first()
        )

        if entry is None:
            return False

        session.delete(entry)
        session.commit()

        return True

    except Exception:
        session.rollback()
        raise

    finally:
        session.close()


# =========================================================
# SEARCH PASSWORD ENTRIES
# =========================================================

def search_password_entries(query):
    if not isinstance(query, str):
        raise TypeError("Search query must be a string.")

    if len(query) > 200:
        raise ValueError("Search query is too long.")

    query = query.strip().casefold()

    if not query:
        return get_all_password_entries()

    entries = get_all_password_entries()

    searchable_fields = (
        "title",
        "website",
        "username",
        "notes",
        "category",
    )

    results = []

    for entry in entries:
        if any(
            query in entry[field].casefold()
            for field in searchable_fields
        ):
            results.append(entry)

    return results


# =========================================================
# CATEGORY MANAGEMENT
# =========================================================

def get_all_categories():
    entries = get_all_password_entries()

    categories = {
        entry["category"]
        for entry in entries
    }

    return sorted(categories, key=str.casefold)


# =========================================================
# PASSWORD ENTRY COUNT
# =========================================================

def get_password_entry_count():
    # Require an unlocked vault before accessing vault statistics.
    get_vault_key()

    session = get_session()

    try:
        return session.query(PasswordEntry).count()

    finally:
        session.close()
