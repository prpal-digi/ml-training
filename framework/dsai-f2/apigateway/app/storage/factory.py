from app.storage.adapters.local import LocalStorageAdapter
from app.storage.adapters.aws import S3StorageAdapter
from app.storage.adapters.azure import AzureBlobStorageAdapter
from app.storage.adapters.gcp import GCSStorageAdapter
from app.storage.adapters import StorageAdapter

def get_storage_adapter(cfg):
   print(f"Getting storage adapter for provider: {cfg['provider']} with config: {cfg}")
   if cfg["provider"].upper() in ("LOCAL", "INTERNAL"):
    return LocalStorageAdapter(cfg["base_path"])

    if cfg["provider"] == "AWS":
        return S3StorageAdapter(
            bucket_name=cfg["bucket_name"],
            region=cfg["region"]
        )

    if cfg["provider"] == "AZURE":
        return AzureBlobStorageAdapter(
            endpoint_url=cfg["endpoint_url"],
            container_name=cfg["container_name"]
        )

    if cfg["provider"] == "GCP":
        return GCSStorageAdapter(
            bucket_name=cfg["bucket_name"],
            project_id=cfg["project_id"]
        )

    raise Exception("Unsupported storage provider")
