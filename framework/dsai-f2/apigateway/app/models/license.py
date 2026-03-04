"""
Maps to: licenses table
"""
from sqlalchemy import Column, BigInteger, String, Enum, DATE, INT, TIMESTAMP, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database.base import Base
from datetime import date


class License(Base):
    __tablename__ = "licenses"

    license_id    = Column(BigInteger, primary_key=True, autoincrement=True)
    customer_id   = Column(BigInteger, ForeignKey("customers.customer_id"), nullable=False)
    api_key       = Column(String(255), nullable=True)
    api_key_type  = Column(Enum("INTERNAL", "EXTERNAL"), nullable=True)
    plan          = Column(String(100), nullable=True)
    environment   = Column(Enum("DEV", "QA", "PROD"), nullable=True)
    start_date    = Column(DATE, nullable=True)
    end_date      = Column(DATE, nullable=True)
    max_users     = Column(INT, nullable=True)
    status        = Column(Enum("ACTIVE", "EXPIRED", "SUSPENDED"), default="ACTIVE")
    created_at    = Column(TIMESTAMP, server_default=func.now())

    # Relationships
    customer      = relationship("Customer", back_populates="licenses")

    def is_expired(self) -> bool:
        if self.end_date is None:
            return False
        return self.end_date < date.today()

    def is_active(self) -> bool:
        return self.status == "ACTIVE" and not self.is_expired()
