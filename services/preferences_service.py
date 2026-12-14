
import json

from config import DATA_DIR, AUTO_LOCK_MINUTES


# =========================================================
# PREFERENCES CONFIGURATION
# =========================================================

PREFERENCES_PATH = DATA_DIR / "vaultx_preferences.json"

ALLOWED_AUTO_LOCK_MINUTES = (1, 5, 10, 15, 30)


# =========================================================
# LOAD PREFERENCES
# =========================================================

def load_preferences():

    defaults = {
        "auto_lock_minutes": AUTO_LOCK_MINUTES
    }

    try:

        data = json.loads(
            PREFERENCES_PATH.read_text(
                encoding="utf-8"
            )
        )

        value = data.get(
            "auto_lock_minutes",
            AUTO_LOCK_MINUTES
        )

        if (
            isinstance(value, int)
            and not isinstance(value, bool)
            and value in ALLOWED_AUTO_LOCK_MINUTES
        ):
            defaults["auto_lock_minutes"] = value

    except (OSError, ValueError, TypeError):
        pass

    return defaults


# =========================================================
# GET AUTO-LOCK DURATION
# =========================================================

def get_auto_lock_minutes():

    return load_preferences()["auto_lock_minutes"]


# =========================================================
# SAVE AUTO-LOCK DURATION
# =========================================================

def set_auto_lock_minutes(minutes):

    if (
        isinstance(minutes, bool)
        or not isinstance(minutes, int)
        or minutes not in ALLOWED_AUTO_LOCK_MINUTES
    ):
        raise ValueError(
            "Choose an auto-lock duration of "
            "1, 5, 10, 15, or 30 minutes."
        )

    DATA_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    temporary = PREFERENCES_PATH.with_suffix(".tmp")

    try:

        temporary.write_text(
            json.dumps(
                {"auto_lock_minutes": minutes},
                indent=2
            ),
            encoding="utf-8",
        )

        temporary.replace(PREFERENCES_PATH)

    except OSError as error:

        try:
            temporary.unlink(missing_ok=True)
        except OSError:
            pass

        raise RuntimeError(
            "Could not save VaultX preferences."
        ) from error

    return minutes
