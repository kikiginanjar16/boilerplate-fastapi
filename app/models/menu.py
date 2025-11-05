from __future__ import annotations

from sqlmodel import Field, SQLModel


class Menu(SQLModel, table=True):
    __tablename__ = "menu"

    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(index=True)
    path: str
    icon: str | None = Field(default=None)
    order: int = Field(default=0)
    parent_id: int | None = Field(default=None, foreign_key="menu.id")
    permission_id: int | None = Field(default=None, foreign_key="permission.id")
