
import os
import sys
import sqlite3
import tempfile
from pathlib import Path

# =========================================================
# APPLICATION CONFIGURATION
# =========================================================

APP_NAME = "VaultX"
APP_VERSION = "1.0.0"

# =========================================================
# PROJECT AND DATA DIRECTORIES
# =========================================================

if getattr(sys, "frozen", False):
    BASE_DIR = Path(sys.executable).resolve().parent

    LOCAL_APP_DATA = Path(
        os.environ.get(
            "LOCALAPPDATA",
            Path.home() / "AppData" / "Local"
        )
    )

    DATA_DIR = LOCAL_APP_DATA / APP_NAME
else:
    BASE_DIR = Path(__file__).resolve().parent
    DATA_DIR = BASE_DIR

DATA_DIR.mkdir(parents=True, exist_ok=True)

# =========================================================
# SAFE LEGACY DATABASE MIGRATION
# =========================================================

DATABASE_PATH = DATA_DIR / "vaultx.db"

if getattr(sys, "frozen", False):

    LEGACY_DATABASE_PATH = BASE_DIR / "vaultx.db"

    if (
        not DATABASE_PATH.exists()
        and LEGACY_DATABASE_PATH.exists()
    ):
        temporary_path = None

        try:
            # Create a unique temporary destination.
            fd, temporary_name = tempfile.mkstemp(
                prefix="vaultx_migration_",
                suffix=".db",
                dir=DATA_DIR,
            )

            os.close(fd)
            temporary_path = Path(temporary_name)

            # SQLite backup API safely includes committed
            # data from the source database and its WAL.
            with sqlite3.connect(
                str(LEGACY_DATABASE_PATH)
            ) as source:

                with sqlite3.connect(
                    str(temporary_path)
                ) as destination:

                    source.backup(destination)

            # Never overwrite an existing destination.
            if not DATABASE_PATH.exists():
                temporary_path.replace(DATABASE_PATH)

        except Exception as error:

            if temporary_path is not None:
                try:
                    temporary_path.unlink(missing_ok=True)
                except OSError:
                    pass

            raise RuntimeError(
                "VaultX could not safely migrate its existing "
                "database. The original database was preserved."
            ) from error

        finally:

            if temporary_path is not None:
                try:
                    temporary_path.unlink(missing_ok=True)
                except OSError:
                    pass

DATABASE_URL = f"sqlite:///{DATABASE_PATH.as_posix()}"

# =========================================================
# APPLICATION THEME
# =========================================================

APP_THEME = "dark"

BACKGROUND = "#0A0A1F"
SURFACE = "#16163A"
SIDEBAR = "#11112D"
CARD = "#16163A"

PRIMARY_COLOR = "#7C3AED"
SECONDARY_COLOR = "#22D3EE"

GRADIENT_START = "#7C3AED"
GRADIENT_END = "#22D3EE"

SUCCESS = "#34D399"
WARNING = "#FBBF24"
DANGER = "#FB3B6B"

TEXT_PRIMARY = "#F8FAFC"
TEXT_SECONDARY = "#A5B4FC"

BORDER = "#30305A"

# =========================================================
# SECURITY CONFIGURATION
# =========================================================

KEY_LENGTH = 32

ARGON2_TIME_COST = 3
ARGON2_MEMORY_COST = 65536
ARGON2_PARALLELISM = 2

AUTO_LOCK_MINUTES = 5
