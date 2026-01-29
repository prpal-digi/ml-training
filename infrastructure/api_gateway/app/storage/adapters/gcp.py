from google.cloud import storage
from .base import StorageAdapter

class GCSStorageAdapter(StorageAdapter):
    def __init__(self, bucket_name, project_id):
        self.client = storage.Client(project=project_id)
        self.bucket = self.client.bucket(bucket_name)

    def upload(self, file, destination_path):
        blob = self.bucket.blob(destination_path)
        blob.upload_from_file(file.file, content_type=file.content_type)
        return f"gs://{self.bucket.name}/{destination_path}"

