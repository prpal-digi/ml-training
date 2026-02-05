import os
from .base import StorageAdapter

class LocalStorageAdapter(StorageAdapter):
    def __init__(self, base_path):
        self.base_path = base_path

    def upload(self, upload_file, target_path: str):
        # Create directory for EXACT target_path
        os.makedirs(os.path.dirname(target_path), exist_ok=True)

        with open(target_path, "wb") as f:
            f.write(upload_file.file.read())

        #return full_path

