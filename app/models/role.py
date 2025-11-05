from __future__ import annotations

from typing import TYPE_CHECKING

from sqlmodel import Field, Relationship, SQLModel

from app.models.links import RolePermissionLink, UserRoleLink

if TYPE_CHECKING:
    from app.models.permission import Permission
    from app.models.user import User


class Role(SQLModel, table=True):
    __tablename__ = "role"

    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(index=True, sa_column_kwargs={"unique": True})
    description: str | None = Field(default=None)

    permissions: list["Permission"] = Relationship(back_populates="roles", link_model=RolePermissionLink)
    users: list["User"] = Relationship(back_populates="roles", link_model=UserRoleLink)
