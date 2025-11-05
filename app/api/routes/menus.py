from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select

from app.core.deps import SessionDep, get_current_active_user
from app.models.menu import Menu
from app.models.user import User
from app.schemas.menu import MenuCreate, MenuRead, MenuUpdate

router = APIRouter(prefix="/menus", tags=["menus"])


def _map_menu(menu: Menu) -> MenuRead:
    return MenuRead(
        id=menu.id,
        name=menu.name,
        path=menu.path,
        icon=menu.icon,
        order=menu.order,
        parent_id=menu.parent_id,
        permission_id=menu.permission_id,
    )


async def _get_menu_or_404(session: AsyncSession, menu_id: int) -> Menu:
    result = await session.execute(select(Menu).where(Menu.id == menu_id))
    menu = result.scalar_one_or_none()
    if menu is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Menu not found")
    return menu


@router.post("", response_model=MenuRead, status_code=status.HTTP_201_CREATED)
async def create_menu(
    payload: MenuCreate,
    _: Annotated[User, Depends(get_current_active_user)],
    session: SessionDep,
) -> MenuRead:
    menu = Menu(**payload.model_dump())
    session.add(menu)
    await session.commit()
    await session.refresh(menu)
    return _map_menu(menu)


@router.get("", response_model=list[MenuRead])
async def list_menus(_: Annotated[User, Depends(get_current_active_user)], session: SessionDep) -> list[MenuRead]:
    result = await session.execute(select(Menu).order_by(Menu.order))
    menus = result.scalars().all()
    return [_map_menu(menu) for menu in menus]


@router.get("/{menu_id}", response_model=MenuRead)
async def get_menu(
    menu_id: int,
    _: Annotated[User, Depends(get_current_active_user)],
    session: SessionDep,
) -> MenuRead:
    menu = await _get_menu_or_404(session, menu_id)
    return _map_menu(menu)


@router.patch("/{menu_id}", response_model=MenuRead)
async def update_menu(
    menu_id: int,
    payload: MenuUpdate,
    _: Annotated[User, Depends(get_current_active_user)],
    session: SessionDep,
) -> MenuRead:
    menu = await _get_menu_or_404(session, menu_id)

    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(menu, key, value)

    session.add(menu)
    await session.commit()
    await session.refresh(menu)
    return _map_menu(menu)


@router.delete("/{menu_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_menu(
    menu_id: int,
    _: Annotated[User, Depends(get_current_active_user)],
    session: SessionDep,
) -> None:
    menu = await _get_menu_or_404(session, menu_id)
    await session.delete(menu)
    await session.commit()
