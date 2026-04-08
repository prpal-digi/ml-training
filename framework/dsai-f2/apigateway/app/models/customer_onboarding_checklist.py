from sqlalchemy import (
    Column,
    BigInteger,
    Integer,
    Enum,
    ForeignKey,
    TIMESTAMP
)
from sqlalchemy.orm import relationship
from app.database.base import Base


class CustomerOnboardingChecklist(Base):
    __tablename__ = "customer_onboarding_checklist"

    customer_checklist_id = Column(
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

    checklist_id = Column(
        BigInteger,
        ForeignKey("onboarding_checklist.checklist_id"),
        nullable=True
    )

    status = Column(
        Enum("PENDING", "COMPLETED", name="checklist_status_enum"),
        nullable=True
    )

    completion_percentage = Column(
        Integer,
        nullable=True
    )

    updated_at = Column(
        TIMESTAMP,
        nullable=True
    )

    # Relationships
    customer = relationship(
        "Customer",
        back_populates="onboarding_checklists"
    )

    checklist = relationship(
        "OnboardingChecklist",
        back_populates="customer_checklists"
    )