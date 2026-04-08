from sqlalchemy import (
    Column,
    BigInteger,
    String,
    Enum,
    TIMESTAMP,
    func
)
from sqlalchemy.orm import relationship
from app.database.base import Base


class AiModel(Base):
    __tablename__ = "ai_models"

    ai_model_id = Column(
        BigInteger,
        primary_key=True,
        index=True,
        autoincrement=True
    )

    model_name = Column(
        String(255),
        nullable=False
    )

    provider = Column(
        Enum("OPENAI", "AWS", "AZURE", "GCP", "LOCAL", name="ai_provider_enum"),
        nullable=True
    )

    model_url = Column(
        String(500),
        nullable=True
    )

    modality = Column(
        String(50),
        nullable=True
    )

    default_version = Column(
        String(50),
        nullable=True
    )

    created_at = Column(
        TIMESTAMP,
        server_default=func.current_timestamp()
    )

    # Relationship
    api_keys = relationship(
        "AiModelKey",
        back_populates="ai_model",
        cascade="all, delete-orphan"
    )