"""
Maps to: file_storage table
"""
from sqlalchemy import Column, BigInteger, String, Enum, TIMESTAMP, CHAR, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database.base import Base


class FileStorage(Base):
    __tablename__ = "file_storage"

    file_id           = Column(CHAR(36), primary_key=True)                          # UUID
    customer_id       = Column(BigInteger, ForeignKey("customers.customer_id"))
    uploaded_by       = Column(BigInteger, ForeignKey("users.user_id"))
    file_name         = Column(String(255), nullable=True)
    file_path         = Column(String(1000), nullable=True)
    file_size_bytes   = Column(BigInteger, nullable=True)
    file_type         = Column(String(50),  nullable=True)
    access_level      = Column(Enum("PRIVATE", "CONFIDENTIAL", "GLOBAL", "TEMP"), nullable=True)
    storage_provider  = Column(String(50),  nullable=True)
    checksum          = Column(String(128), nullable=True)
    virus_scan_status = Column(Enum("PENDING", "CLEAN", "INFECTED"), default="PENDING")
    virus_scan_date   = Column(TIMESTAMP, nullable=True)
    status            = Column(Enum("ACTIVE", "DELETED"), default="ACTIVE")
    uploaded_at       = Column(TIMESTAMP, server_default=func.now())
    updated_at        = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

    # Relationships
    customer  = relationship("Customer", back_populates="file_uploads")
    # uploader  = relationship("User",     back_populates="file_uploads")
