"""
MySQL session — SQLAlchemy engine + session factory.
Connection URL is the only thing that differs from other relational DBs.
"""
from typing import Generator
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from app.database.base import BaseDatabase
from app.config.settings import get_settings
from app.utils.logger import get_logger

logger   = get_logger(__name__)
settings = get_settings()

MYSQL_URL = (
    f"mysql+mysqlconnector://{settings.DB_USERNAME}:{settings.DB_PASSWORD}"
    f"@{settings.DB_HOST}:{settings.DB_PORT}/{settings.DB_NAME}"
)


class MySQLDatabase(BaseDatabase):

    def __init__(self):
        self._engine = create_engine(
            MYSQL_URL,
            pool_size    = settings.DB_POOL_SIZE,
            max_overflow = 10,
            pool_timeout = 30,
            pool_recycle = 1800,
            echo         = settings.DEBUG,
        )
        self._session_factory = sessionmaker(
            bind       = self._engine,
            autocommit = False,
            autoflush  = False,
        )
        logger.info(f"MySQLDatabase ready: {settings.DB_HOST}:{settings.DB_PORT}/{settings.DB_NAME}")

    def get_engine(self):
        return self._engine

    def get_session_factory(self):
        return self._session_factory

    def get_db(self) -> Generator[Session, None, None]:
        db = self._session_factory()
        try:
            yield db
            db.commit()
        except Exception:
            db.rollback()
            raise
        finally:
            db.close()


# ── Singleton ──
_instance: MySQLDatabase | None = None

def get_mysql_database() -> MySQLDatabase:
    global _instance
    if _instance is None:
        _instance = MySQLDatabase()
    return _instance


def get_db() -> Generator[Session, None, None]:
    """FastAPI Depends() shortcut."""
    yield from get_mysql_database().get_db()
