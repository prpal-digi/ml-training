import boto3
from .base import StorageAdapter

class S3StorageAdapter(StorageAdapter):
    def __init__(self, bucket_name, region):
        self.bucket = bucket_name
        self.client = boto3.client("s3", region_name=region)

    def upload(self, file, destination_path):
        self.client.upload_fileobj(
            file.file,
            self.bucket,
            destination_path,
            ExtraArgs={"ContentType": file.content_type}
        )
        return f"s3://{self.bucket}/{destination_path}"

