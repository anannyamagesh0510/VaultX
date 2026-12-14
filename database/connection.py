
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, declarative_base

from config import DATABASE_URL, DATABASE_PATH


# =========================================================
# DATABASE ENGINE
# =========================================================

engine = create_engine(
    DATABASE_URL,
    connect_args={
        "check_same_thread": False,
        "timeout": 30,
    },
    pool_pre_ping=True,
    echo=False,
)


# =========================================================
# SQLITE CONFIGURATION
# =========================================================

@event.listens_for(engine, "connect")
def configure_sqlite(dbapi_connection, connection_record):

    cursor = dbapi_connection.cursor()

    try:
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.execute("PRAGMA journal_mode=WAL")
        cursor.execute("PRAGMA synchronous=FULL")
        cursor.execute("PRAGMA busy_timeout=30000")
    finally:
        cursor.close()


# =========================================================
# SESSION FACTORY
# =========================================================

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
    expire_on_commit=False,
)


# =========================================================
# DECLARATIVE BASE
# =========================================================

Base = declarative_base()


# =========================================================
# DATABASE SESSION
# =========================================================

def get_session():
    return SessionLocal()


# =========================================================
# DATABASE INITIALIZATION
# =========================================================

def init_database():

    from database import models

    DATABASE_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    Base.metadata.create_all(bind=engine)

    print("VaultX database initialized.")
    print(f"Database location: {DATABASE_PATH}")
    print(f"Database exists: {DATABASE_PATH.exists()}")
