"""
Postgres session — stub.
TODO: pip install psycopg2-binary, then set DB_TYPE=postgres in .env.
Only the connection URL differs from MySQL — operations are shared.
"""
from typing import Generator
from sqlalchemy.orm import Session
from app.database.base import BaseDatabase
from app.utils.logger import get_logger

logger = get_logger(__name__)


class PostgresDatabase(BaseDatabase):

    def __init__(self):
        # TODO: Uncomment and configure when switching to Postgres
        # from sqlalchemy import create_engine
        # from sqlalchemy.orm import sessionmaker
        # from app.config.settings import get_settings
        # settings = get_settings()
        # POSTGRES_URL = (
        #     f"postgresql+psycopg2://{settings.DB_USERNAME}:{settings.DB_PASSWORD}"
        #     f"@{settings.DB_HOST}:{settings.DB_PORT}/{settings.DB_NAME}"
        # )
        # self._engine = create_engine(POSTGRES_URL, pool_size=settings.DB_POOL_SIZE)
        # self._session_factory = sessionmaker(bind=self._engine, autocommit=False, autoflush=False)
        raise NotImplementedError("PostgresDatabase not yet configured. See sessions/postgres.py")

    def get_engine(self):
        raise NotImplementedError

    def get_session_factory(self):
        raise NotImplementedError

    def get_db(self) -> Generator[Session, None, None]:
        raise NotImplementedError
