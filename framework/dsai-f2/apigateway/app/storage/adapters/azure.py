from azure.identity import DefaultAzureCredential
from azure.storage.blob import BlobServiceClient
from .base import StorageAdapter

class AzureBlobStorageAdapter(StorageAdapter):
    def __init__(self, endpoint_url, container_name):
        credential = DefaultAzureCredential()
        self.client = BlobServiceClient(
            account_url=endpoint_url,
            credential=credential
        )
        self.container = self.client.get_container_client(container_name)

    def upload(self, file, destination_path):
        blob = self.container.get_blob_client(destination_path)
        blob.upload_blob(file.file, overwrite=True)
        return blob.url
