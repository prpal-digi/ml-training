"""
Maps to: tools_integration table
"""
from sqlalchemy import Column, BigInteger, String, Enum, TIMESTAMP, Text, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database.base import Base


class ToolsIntegration(Base):
    __tablename__ = "tools_integration"

    tool_id           = Column(BigInteger, primary_key=True, autoincrement=True)
    customer_id       = Column(BigInteger, ForeignKey("customers.customer_id"), nullable=True)
    tool_name         = Column(String(255), nullable=True)
    environment       = Column(Enum("DEV", "QA", "PROD"), nullable=True)
    key_name          = Column(String(255), nullable=True)
    api_key_encrypted = Column(Text, nullable=True)
    created_at        = Column(TIMESTAMP, server_default=func.now())
    expires_at        = Column(TIMESTAMP, nullable=True)

    # Relationships
    customer          = relationship("Customer", back_populates="tools_integrations")
