"""
Maps to: user_tokens table
"""
from sqlalchemy import Column, BigInteger, String, TIMESTAMP, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database.base import Base


class UserToken(Base):
    __tablename__ = "user_tokens"

    token_id              = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id               = Column(BigInteger, ForeignKey("users.user_id"), nullable=True)
    token                 = Column(String(500), nullable=True)
    token_expiration_time = Column(TIMESTAMP, nullable=True)
    created_at            = Column(TIMESTAMP, server_default=func.now())
    updated_at            = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

    # Relationships
    user                  = relationship("User", back_populates="tokens")
