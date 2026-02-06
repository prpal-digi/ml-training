from app.db.base import BaseDB
from contextlib import contextmanager

class PostgresDB(BaseDB):

    def get_connection(self):
        raise NotImplementedError("Postgres connection not implemented")

    @contextmanager
    def transaction(self):
        raise NotImplementedError("Postgres transaction not implemented")

    def validate_tenant_and_user(self, tenant_code, username, api_key):
        raise NotImplementedError

    def get_storage_provider_config(self, customer_id, environment):
        raise NotImplementedError

    def insert_file_storage(self, **kwargs):
        raise NotImplementedError
