"""
Maps to: file_upload_policies table
"""
from sqlalchemy import Column, BigInteger, String, Boolean, INT, TIMESTAMP, JSON, Text, DECIMAL, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database.base import Base


class FileUploadPolicy(Base):
    __tablename__ = "file_upload_policies"

    policy_id                = Column(BigInteger, primary_key=True, autoincrement=True)
    customer_id              = Column(BigInteger, ForeignKey("customers.customer_id"), nullable=True)
    policy_name              = Column(String(255), nullable=True)
    policy_description       = Column(Text, nullable=True)
    max_file_size_mb         = Column(INT, nullable=True)
    allowed_file_types       = Column(JSON, nullable=True)     # e.g. ["pdf", "png", "csv"]
    blocked_file_types       = Column(JSON, nullable=True)     # e.g. ["exe", "bat"]
    max_files_per_user_daily = Column(INT, nullable=True)
    max_total_storage_gb     = Column(DECIMAL(10, 2), nullable=True)
    require_virus_scan       = Column(Boolean, default=True)
    is_active                = Column(Boolean, default=True)
    created_at               = Column(TIMESTAMP, server_default=func.now())
    updated_at               = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

    # Relationships
    customer                 = relationship("Customer", back_populates="file_upload_policies")
