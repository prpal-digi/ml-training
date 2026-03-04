"""
Maps to: idp_config table
"""
from sqlalchemy import Column, BigInteger, String, Enum, Boolean, TIMESTAMP, JSON, Text, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database.base import Base


class IDPConfig(Base):
    __tablename__ = "idp_config"

    idp_id                   = Column(BigInteger, primary_key=True, autoincrement=True)
    fusion_config_id         = Column(BigInteger, ForeignKey("fusion_config.fusion_config_id"), nullable=True)
    provider                 = Column(Enum("OKTA", "AZURE_AD", "KEYCLOAK"), nullable=True)
    protocol                 = Column(Enum("OIDC", "SAML"), nullable=True)
    client_id                = Column(String(255), nullable=True)
    client_secret_encrypted  = Column(String(500), nullable=True)
    issuer_url               = Column(String(500), nullable=True)
    redirect_url             = Column(String(500), nullable=True)
    scopes                   = Column(JSON, nullable=True)
    metadata_xml             = Column(Text, nullable=True)
    config_json              = Column(JSON, nullable=True)
    is_enabled               = Column(Boolean, default=True)
    created_at               = Column(TIMESTAMP, server_default=func.now())

    # Relationships
    fusion_config            = relationship("FusionConfig", back_populates="idp_configs")
