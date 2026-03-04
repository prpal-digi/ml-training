"""
Maps to: ai_models + ai_model_keys tables
"""
from sqlalchemy import Column, BigInteger, String, Enum, Boolean, TIMESTAMP, Text, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database.base import Base


class AIModel(Base):
    __tablename__ = "ai_models"

    ai_model_id     = Column(BigInteger, primary_key=True, autoincrement=True)
    model_name      = Column(String(255), nullable=False)
    provider        = Column(Enum("OPENAI", "AWS", "AZURE", "GCP", "LOCAL"), nullable=True)
    model_url       = Column(String(500), nullable=True)
    modality        = Column(String(50),  nullable=True)
    default_version = Column(String(50),  nullable=True)
    created_at      = Column(TIMESTAMP, server_default=func.now())

    # Relationships
    keys            = relationship("AIModelKey", back_populates="ai_model")


class AIModelKey(Base):
    __tablename__ = "ai_model_keys"

    api_key_id        = Column(BigInteger, primary_key=True, autoincrement=True)
    customer_id       = Column(BigInteger, ForeignKey("customers.customer_id"), nullable=True)
    ai_model_id       = Column(BigInteger, ForeignKey("ai_models.ai_model_id"), nullable=True)
    api_key_encrypted = Column(Text, nullable=True)
    is_active         = Column(Boolean, default=True)
    scope             = Column(Enum("DEV", "QA", "PROD"), nullable=True)
    created_at        = Column(TIMESTAMP, server_default=func.now())

    # Relationships
    customer          = relationship("Customer", back_populates="ai_model_keys")
    ai_model          = relationship("AIModel",  back_populates="keys")
