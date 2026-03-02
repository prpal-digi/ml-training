"""
User DB operations — SQLAlchemy ORM.
"""
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.user import User
from app.utils.logger import get_logger

logger = get_logger(__name__)


def get_user_by_email(db: Session, email: str) -> User | None:
    return (
        db.query(User)
        .filter(User.email == email, User.status == "ACTIVE")
        .first()
    )


def get_user_by_username(db: Session, username: str) -> User | None:
    return (
        db.query(User)
        .filter(User.username == username, User.status == "ACTIVE")
        .first()
    )


def get_user_by_id(db: Session, user_id: int) -> User | None:
    return db.query(User).filter(User.user_id == user_id).first()


def create_user(db: Session, **data) -> User:
    user = User(**data)
    db.add(user)
    db.flush()
    db.refresh(user)
    logger.info(f"User created: user_id={user.user_id}, email={user.email}")
    return user


def update_last_login(db: Session, user_id: int) -> None:
    db.query(User).filter(User.user_id == user_id).update(
        {"last_login": func.now()}
    )
    db.flush()
    logger.info(f"Last login updated: user_id={user_id}")
