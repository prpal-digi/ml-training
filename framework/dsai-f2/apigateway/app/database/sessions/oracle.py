"""
Oracle session — stub.
TODO: pip install cx_oracle, then set DB_TYPE=oracle in .env.
Only the connection URL differs from MySQL — operations are shared.
"""
from typing import Generator
from sqlalchemy.orm import Session
from app.database.base import BaseDatabase
from app.utils.logger import get_logger

logger = get_logger(__name__)


class OracleDatabase(BaseDatabase):

    def __init__(self):
        # TODO: Uncomment and configure when switching to Oracle
        # from sqlalchemy import create_engine
        # from sqlalchemy.orm import sessionmaker
        # from app.config.settings import get_settings
        # settings = get_settings()
        # ORACLE_URL = (
        #     f"oracle+cx_oracle://{settings.DB_USERNAME}:{settings.DB_PASSWORD}"
        #     f"@{settings.DB_HOST}:{settings.DB_PORT}/{settings.DB_NAME}"
        # )
        # self._engine = create_engine(ORACLE_URL, pool_size=settings.DB_POOL_SIZE)
        # self._session_factory = sessionmaker(bind=self._engine, autocommit=False, autoflush=False)
        raise NotImplementedError("OracleDatabase not yet configured. See sessions/oracle.py")

    def get_engine(self):
        raise NotImplementedError

    def get_session_factory(self):
        raise NotImplementedError

    def get_db(self) -> Generator[Session, None, None]:
        raise NotImplementedError
