"""
Maps to: storage_provider_config table
"""
from sqlalchemy import Column, BigInteger, String, Enum, TIMESTAMP, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database.base import Base


class StorageProviderConfig(Base):
    __tablename__ = "storage_provider_config"

    storage_provider_id = Column(BigInteger, primary_key=True, autoincrement=True)
    customer_id         = Column(BigInteger, ForeignKey("customers.customer_id"), nullable=True)
    provider            = Column(Enum("LOCAL", "AWS", "FTP","SCP","AZURE", "GCP"), nullable=True)
    bucket_name         = Column(String(255), nullable=True)
    container_name      = Column(String(255), nullable=True)
    base_path           = Column(String(500), nullable=True)
    region              = Column(String(100), nullable=True)
    project_id          = Column(String(255), nullable=True)
    endpoint_url        = Column(String(255), nullable=True)
    environment         = Column(Enum("DEV", "QA", "PROD"), nullable=True)
    created_at          = Column(TIMESTAMP, server_default=func.now())
    updated_at          = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

    # Relationships
    customer            = relationship("Customer", back_populates="storage_provider_configs")
