from __future__ import annotations

from typing import TYPE_CHECKING

from sqlmodel import Field, Relationship, SQLModel

from app.models.links import RolePermissionLink

if TYPE_CHECKING:
    from app.models.role import Role


class Permission(SQLModel, table=True):
    __tablename__ = "permission"

    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(index=True, sa_column_kwargs={"unique": True})
    description: str | None = Field(default=None)

    roles: list["Role"] = Relationship(back_populates="permissions", link_model=RolePermissionLink)
