"""
Maps to: service_enablement + data_models + onboarding_checklist tables
"""
from sqlalchemy import Column, BigInteger, String, Boolean, Enum, TIMESTAMP, JSON, INT, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database.base import Base


class ServiceEnablement(Base):
    __tablename__ = "service_enablement"

    service_id       = Column(BigInteger, primary_key=True, autoincrement=True)
    fusion_config_id = Column(BigInteger, ForeignKey("fusion_config.fusion_config_id"), nullable=True)
    service_code     = Column(String(100), nullable=True)
    service_name     = Column(String(255), nullable=True)
    is_enabled       = Column(Boolean, default=False)
    created_at       = Column(TIMESTAMP, server_default=func.now())

    # Relationships
    fusion_config    = relationship("FusionConfig", back_populates="service_enablements")


class DataModel(Base):
    __tablename__ = "data_models"

    data_model_id      = Column(BigInteger, primary_key=True, autoincrement=True)
    fusion_config_id   = Column(BigInteger, ForeignKey("fusion_config.fusion_config_id"), nullable=True)
    data_model_name    = Column(String(255), nullable=True)
    data_model_version = Column(String(50),  nullable=True)
    storage_type       = Column(Enum("S3", "DB", "FILESYSTEM"), nullable=True)
    is_active          = Column(Boolean, default=True)
    model_metadata      = Column(JSON, nullable=True)
    created_at         = Column(TIMESTAMP, server_default=func.now())

    # Relationships
    fusion_config      = relationship("FusionConfig", back_populates="data_models")


class OnboardingChecklist(Base):
    __tablename__ = "onboarding_checklist"

    checklist_id   = Column(BigInteger, primary_key=True, autoincrement=True)
    checklist_name = Column(String(255), nullable=True)
    description    = Column(String(1000), nullable=True)
    category       = Column(String(100),  nullable=True)
    is_mandatory   = Column(Boolean, default=False)
    created_at     = Column(TIMESTAMP, server_default=func.now())


class CustomerOnboardingChecklist(Base):
    __tablename__ = "customer_onboarding_checklist"

    customer_checklist_id  = Column(BigInteger, primary_key=True, autoincrement=True)
    customer_id            = Column(BigInteger, ForeignKey("customers.customer_id"), nullable=True)
    checklist_id           = Column(BigInteger, ForeignKey("onboarding_checklist.checklist_id"), nullable=True)
    status                 = Column(Enum("PENDING", "COMPLETED"), default="PENDING")
    completion_percentage  = Column(INT, nullable=True)
    updated_at             = Column(TIMESTAMP, nullable=True)
