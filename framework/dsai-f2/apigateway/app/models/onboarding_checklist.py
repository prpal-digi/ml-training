from sqlalchemy import (
    Column,
    BigInteger,
    String,
    Text,
    Boolean,
    TIMESTAMP,
    func
)
from sqlalchemy.orm import relationship
from app.database.base import Base


class OnboardingChecklist(Base):
    __tablename__ = "onboarding_checklist"

    checklist_id = Column(
        BigInteger,
        primary_key=True,
        index=True,
        autoincrement=True
    )

    checklist_name = Column(
        String(255),
        nullable=True
    )

    description = Column(
        Text,
        nullable=True
    )

    category = Column(
        String(100),
        nullable=True
    )

    is_mandatory = Column(
        Boolean,
        nullable=True
    )

    created_at = Column(
        TIMESTAMP,
        server_default=func.current_timestamp()
    )

    # Relationship
    customer_checklists = relationship(
        "CustomerOnboardingChecklist",
        back_populates="checklist"
    )