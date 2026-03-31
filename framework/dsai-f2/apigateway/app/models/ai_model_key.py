from sqlalchemy import (
    Column,
    BigInteger,
    Boolean,
    Enum,
    ForeignKey,
    TIMESTAMP,
    Text,
    func
)
from sqlalchemy.orm import relationship
from app.database.base import Base


class AiModelKey(Base):
    __tablename__ = "ai_model_keys"

    api_key_id = Column(
        BigInteger,
        primary_key=True,
        index=True,
        autoincrement=True
    )

    customer_id = Column(
        BigInteger,
        ForeignKey("customers.customer_id"),
        nullable=True
    )

    ai_model_id = Column(
        BigInteger,
        ForeignKey("ai_models.ai_model_id"),
        nullable=True
    )

    api_key_encrypted = Column(
        Text,
        nullable=True
    )

    is_active = Column(
        Boolean,
        default=True
    )

    scope = Column(
        Enum("DEV", "QA", "PROD", name="ai_key_scope_enum"),
        nullable=True
    )

    created_at = Column(
        TIMESTAMP,
        server_default=func.current_timestamp()
    )

    # Relationships
    customer = relationship(
        "Customer",
        back_populates="ai_model_keys"
    )

    ai_model = relationship(
        "AiModel",
        back_populates="api_keys"
    )