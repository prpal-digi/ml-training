from abc import ABC, abstractmethod
from contextlib import contextmanager

class BaseDB(ABC):

    @abstractmethod
    def get_connection(self):
        pass

    @contextmanager
    @abstractmethod
    def transaction(self):
        pass

    # -------- READ OPERATIONS --------
    @abstractmethod
    def validate_tenant_and_user(self, tenant_code, username, api_key):
        pass

    @abstractmethod
    def get_storage_provider_config(self, customer_id, environment):
        pass

    # -------- WRITE OPERATIONS --------
    @abstractmethod
    def insert_file_storage(self, **kwargs):
        pass
