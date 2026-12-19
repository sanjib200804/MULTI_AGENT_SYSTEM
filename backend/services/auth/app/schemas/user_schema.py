from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, EmailStr, ConfigDict


class UserBase(BaseModel):
    fullname: str
    email: EmailStr
    avatar: str


class UserCreate(UserBase):
    firebase_id: str


class UserResponse(UserBase):
    id: UUID
    tokens: int
    token_limit: int
    tokens_reset_at: datetime
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)


class TokenLoginRequest(BaseModel):
    id_token: str


class ConsumeTokensRequest(BaseModel):
    user_id: UUID
    tokens_used: int
