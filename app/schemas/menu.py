from typing import Optional

from sqlmodel import SQLModel


class MenuBase(SQLModel):
    name: str
    path: str
    icon: Optional[str] = None
    order: int = 0
    parent_id: Optional[int] = None
    permission_id: Optional[int] = None


class MenuCreate(MenuBase):
    pass


class MenuRead(MenuBase):
    id: int


class MenuUpdate(SQLModel):
    name: Optional[str] = None
    path: Optional[str] = None
    icon: Optional[str] = None
    order: Optional[int] = None
    parent_id: Optional[int] = None
    permission_id: Optional[int] = None
