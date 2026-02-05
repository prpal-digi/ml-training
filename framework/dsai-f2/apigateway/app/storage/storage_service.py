# app/storage/storage_service.py
import os
import uuid
import hashlib

from app.storage.factory import get_storage_adapter
from app.config_loader import ENVIRONMENT
from app.db.factory import get_db


# --------------------------------------------------
# Utility: checksum
# --------------------------------------------------
def calculate_checksum(file_path, algo="sha256"):
    hash_func = hashlib.sha256() if algo == "sha256" else hashlib.md5()

    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            hash_func.update(chunk)

    return hash_func.hexdigest()


# --------------------------------------------------
# Main file storage service
# --------------------------------------------------
def store_file(
    customer_id: int,
    user_id: int,
    upload_file,
    access_level: str,
):
    """
    Orchestrates:
    - storage config lookup
    - adapter selection
    - file upload
    - checksum + size calculation
    - DB persistence (transaction-safe)
    """

    db = get_db()

    # --------------------------------------------------
    # 1. Load storage provider config (READ)
    # --------------------------------------------------
    storage_cfg = db.get_storage_provider_config(
        customer_id=customer_id,
        environment=ENVIRONMENT
    )

    if not storage_cfg:
        raise RuntimeError("Storage provider configuration not found")

    # --------------------------------------------------
    # 2. Build final file path (SINGLE source of truth)
    # --------------------------------------------------
    base_path = storage_cfg["base_path"]
    os.makedirs(base_path, exist_ok=True)

    file_id = str(uuid.uuid4())
    file_name = upload_file.filename

    file_path = os.path.join(base_path, f"{file_id}_{file_name}")

    # --------------------------------------------------
    # 3. Store file via adapter (LOCAL / S3 / etc.)
    # --------------------------------------------------
    adapter = get_storage_adapter(storage_cfg)
    adapter.upload(upload_file, file_path)

    if not os.path.exists(file_path):
        raise RuntimeError("File upload failed; file not found on disk")

    # --------------------------------------------------
    # 4. Post-processing
    # --------------------------------------------------
    size = os.path.getsize(file_path)
    checksum = calculate_checksum(file_path)
    file_type = os.path.splitext(file_name)[1].lstrip(".").lower()

    # --------------------------------------------------
    # 5. Persist metadata (WRITE → transaction-safe)
    # --------------------------------------------------
    db.insert_file_storage(
        file_id=file_id,
        customer_id=customer_id,
        user_id=user_id,
        file_name=file_name,
        file_path=file_path,
        size=size,
        file_type=file_type,
        access_level=access_level,
        storage_provider=storage_cfg["provider"],
        checksum=checksum
    )

    # --------------------------------------------------
    # 6. Return normalized response
    # --------------------------------------------------
    return {
        "file_id": file_id,
        "file_name": file_name,
        "file_path": file_path,
        "file_size_bytes": size,
        "file_type": file_type,
        "access_level": access_level,
        "storage_provider": storage_cfg["provider"],
        "checksum": checksum
    }
