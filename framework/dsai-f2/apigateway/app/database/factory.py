"""
DB Factory — single entry point for all DB access.

Structure:
    database/
    ├── sessions/         ← one file per DB, only connection URL differs
    │   ├── mysql.py
    │   ├── postgres.py
    │   ├── oracle.py
    │   └── sqlserver.py
    ├── operations/       ← ONE shared set, works for all relational DBs
    │   ├── customer.py      SQLAlchemy ORM queries are DB-agnostic
    │   ├── user.py
    │   └── ...
    └── factory.py        ← YOU ARE HERE

Why single operations folder?
    SQLAlchemy ORM handles SQL dialect differences internally.
    db.query(User).filter(...).first() works on MySQL, Postgres, Oracle, SQLServer.
    Only the connection URL in sessions/ needs to change per DB.

MongoDB?
    Not supported by SQLAlchemy. Add database/mongodb/ separately using Motor/PyMongo.

Usage:
    from app.database.factory import get_db, get_operations

    db:  Session = Depends(get_db)          # in routes
    ops = get_operations()                   # in services
    user = ops.get_user_by_email(db, email)
"""
import os
from types import ModuleType
from app.database.base import BaseDatabase
from app.utils.logger import get_logger

logger  = get_logger(__name__)
DB_TYPE = os.getenv("DB_TYPE", "mysql").lower()


# ── 1. Session ───────────────────────────────────────────────────────────────

def get_database() -> BaseDatabase:
    """Returns the correct BaseDatabase instance based on DB_TYPE."""
    logger.info(f"DB_TYPE: {DB_TYPE}")

    if DB_TYPE == "mysql":
        from app.database.sessions.mysql import get_mysql_database
        return get_mysql_database()

    if DB_TYPE == "postgres":
        from app.database.sessions.postgres import PostgresDatabase
        return PostgresDatabase()

    if DB_TYPE == "oracle":
        from app.database.sessions.oracle import OracleDatabase
        return OracleDatabase()

    if DB_TYPE == "sqlserver":
        from app.database.sessions.sqlserver import SQLServerDatabase
        return SQLServerDatabase()

    raise ValueError(
        f"Unsupported DB_TYPE: '{DB_TYPE}'. "
        f"Choose from: mysql, postgres, oracle, sqlserver"
    )


def get_db():
    """
    FastAPI Depends() shortcut.
    Usage: db: Session = Depends(get_db)
    """
    yield from get_database().get_db()


# ── 2. Operations ────────────────────────────────────────────────────────────

def get_operations() -> ModuleType:
    """
    Returns the shared operations module.
    Same operations work for all relational DBs — SQLAlchemy handles dialects.

    Usage in services:
        ops  = get_operations()
        user = ops.get_user_by_email(db, email)
    """
    import app.database.operations as ops
    return ops
