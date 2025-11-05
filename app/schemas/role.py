from typing import Optional

from pydantic import Field
from sqlmodel import SQLModel


class RoleBase(SQLModel):
    name: str
    description: Optional[str] = None


class RoleCreate(RoleBase):
    permission_ids: list[int] = Field(default_factory=list)


class RoleRead(RoleBase):
    id: int
    permissions: list[str] = Field(default_factory=list)


class RoleUpdate(SQLModel):
    name: Optional[str] = None
    description: Optional[str] = None
    permission_ids: Optional[list[int]] = None
