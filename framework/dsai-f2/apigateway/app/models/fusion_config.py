"""
Maps to: fusion_config table
"""
from sqlalchemy import Column, BigInteger, Boolean, Enum, TIMESTAMP, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database.base import Base


class FusionConfig(Base):
    __tablename__ = "fusion_config"

    fusion_config_id       = Column(BigInteger, primary_key=True, autoincrement=True)
    customer_id            = Column(BigInteger, ForeignKey("customers.customer_id"), nullable=True)
    external_auth_required = Column(Boolean, default=False)
    environment            = Column(Enum("DEV", "QA", "PROD"), nullable=True)
    status                 = Column(Enum("ACTIVE", "INACTIVE"), default="ACTIVE")
    created_at             = Column(TIMESTAMP, server_default=func.now())
    updated_at             = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

    # Relationships
    customer               = relationship("Customer",          back_populates="fusion_configs")
    idp_configs            = relationship("IdpConfig",         back_populates="fusion_config")
    services               = relationship("ServiceEnablement", back_populates="fusion_config")
    data_models            = relationship("DataModel",         back_populates="fusion_config")
