from typing import Optional

from pydantic import EmailStr, Field
from sqlmodel import SQLModel


class UserBase(SQLModel):
    email: EmailStr
    is_active: bool = True


class UserCreate(UserBase):
    password: str = Field(min_length=8)
    role_ids: list[int] = Field(default_factory=list)


class UserRead(UserBase):
    id: int
    roles: list[str] = Field(default_factory=list)


class UserUpdate(SQLModel):
    email: Optional[EmailStr] = None
    password: Optional[str] = Field(default=None, min_length=8)
    is_active: Optional[bool] = None
    role_ids: Optional[list[int]] = None
