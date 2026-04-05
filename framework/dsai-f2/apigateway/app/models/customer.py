"""
Maps to: customers table
"""
from sqlalchemy import Column, BigInteger, String, Enum, TIMESTAMP
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database.base import Base


class Customer(Base):
    __tablename__ = "customers"

    customer_id      = Column(BigInteger, primary_key=True, autoincrement=True)
    customer_code    = Column(String(100), unique=True, nullable=False)
    customer_name    = Column(String(255), nullable=False)
    contact_email    = Column(String(255), nullable=True)
    contact_address  = Column(String(500), nullable=True)
    contact_phone    = Column(String(50),  nullable=True)
    status           = Column(Enum("ACTIVE", "INACTIVE", "SUSPENDED"), default="ACTIVE")
    created_at       = Column(TIMESTAMP, server_default=func.now())
    updated_at       = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

    # Relationships
    users                    = relationship("User",                  back_populates="customer")
    licenses                 = relationship("Licenses",              back_populates="customer")
    storage_provider_configs = relationship("StorageProviderConfig", back_populates="customer")
    file_uploads             = relationship("FileStorage",           back_populates="customer")
    fusion_configs           = relationship("FusionConfig",          back_populates="customer")
    ai_model_keys            = relationship("AiModelKey",            back_populates="customer")
    tools_integrations       = relationship("ToolsIntegration",      back_populates="customer")
    file_upload_policies     = relationship("fileUploadPolicies",    back_populates="customer")
    onboarding_checklists    = relationship("CustomerOnboardingChecklist", back_populates="customer")
