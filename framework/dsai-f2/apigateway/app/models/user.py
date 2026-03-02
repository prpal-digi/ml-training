"""
Maps to: users table
"""
from sqlalchemy import Column, BigInteger, String, Enum, TIMESTAMP, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database.base import Base


class User(Base):
    __tablename__ = "users"

    user_id        = Column(BigInteger, primary_key=True, autoincrement=True)
    customer_id    = Column(BigInteger, ForeignKey("customers.customer_id"), nullable=True)
    first_name     = Column(String(100), nullable=True)
    last_name      = Column(String(100), nullable=True)
    username       = Column(String(100), unique=True, nullable=True)
    password_hash  = Column(String(255), nullable=True)
    email          = Column(String(255), nullable=True)
    status         = Column(Enum("ACTIVE", "INACTIVE"), default="ACTIVE")
    last_login     = Column(TIMESTAMP, nullable=True)
    created_at     = Column(TIMESTAMP, server_default=func.now())
    updated_at     = Column(TIMESTAMP, server_default=func.now(), onupdate=func.now())

    # Relationships
    customer       = relationship("Customer",     back_populates="users")
    file_uploads   = relationship("FileStorage",  back_populates="uploader")
    tokens         = relationship("UserToken",    back_populates="user")
    roles          = relationship("Role",         secondary="user_roles", back_populates="users")
