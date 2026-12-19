import uuid
from datetime import datetime, timedelta, timezone
from sqlalchemy import Column, DateTime, Integer, String
from sqlalchemy.dialects.postgresql import UUID
from app.database.database import Base

DEFAULT_TOKEN_LIMIT = 10000
TOKEN_RESET_HOURS = 5


def default_reset_time() -> datetime:
    return datetime.now(timezone.utc) + timedelta(hours=TOKEN_RESET_HOURS)


class UserModel(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, unique=True, index=True)
    fullname = Column(String)
    email = Column(String, unique=True, nullable=True, index=True)
    firebase_id = Column(String, nullable=False, unique=True, index=True)
    avatar = Column(String, index=True)
    tokens = Column(Integer, nullable=False, default=DEFAULT_TOKEN_LIMIT)
    token_limit = Column(Integer, nullable=False, default=DEFAULT_TOKEN_LIMIT)
    tokens_reset_at = Column(DateTime(timezone=True), nullable=False, default=default_reset_time)
    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )
