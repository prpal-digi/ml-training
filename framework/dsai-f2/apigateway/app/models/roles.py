"""
Maps to: roles + user_roles tables
"""
from sqlalchemy import Column, BigInteger, String, TIMESTAMP, ForeignKey, Table
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database.base import Base

# Association table
user_roles = Table(
    "user_roles",
    Base.metadata,
    Column("user_id",     BigInteger, ForeignKey("users.user_id"),   primary_key=True),
    Column("role_id",     BigInteger, ForeignKey("roles.role_id"),   primary_key=True),
    Column("assigned_at", TIMESTAMP,  server_default=func.now()),
)


class Role(Base):
    __tablename__ = "roles"

    role_id     = Column(BigInteger, primary_key=True, autoincrement=True)
    role_name   = Column(String(100), nullable=True)
    role_scope  = Column(String(100), nullable=True)
    description = Column(String(255), nullable=True)

    # Relationships
    users       = relationship("User", secondary="user_roles", back_populates="roles")
