from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select

from app.core.deps import SessionDep, get_current_active_user
from app.models.permission import Permission
from app.models.user import User
from app.schemas.permission import PermissionCreate, PermissionRead, PermissionUpdate

router = APIRouter(prefix="/permissions", tags=["permissions"])


def _map_permission(permission: Permission) -> PermissionRead:
    return PermissionRead(id=permission.id, name=permission.name, description=permission.description)


async def _get_permission_or_404(session: AsyncSession, permission_id: int) -> Permission:
    result = await session.execute(select(Permission).where(Permission.id == permission_id))
    permission = result.scalar_one_or_none()
    if permission is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Permission not found")
    return permission


@router.post("", response_model=PermissionRead, status_code=status.HTTP_201_CREATED)
async def create_permission(
    payload: PermissionCreate,
    _: Annotated[User, Depends(get_current_active_user)],
    session: SessionDep,
) -> PermissionRead:
    existing = await session.execute(select(Permission).where(Permission.name == payload.name))
    if existing.scalar_one_or_none() is not None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Permission already exists")

    permission = Permission(name=payload.name, description=payload.description)
    session.add(permission)
    await session.commit()
    await session.refresh(permission)
    return _map_permission(permission)


@router.get("", response_model=list[PermissionRead])
async def list_permissions(_: Annotated[User, Depends(get_current_active_user)], session: SessionDep) -> list[PermissionRead]:
    result = await session.execute(select(Permission))
    permissions = result.scalars().all()
    return [_map_permission(permission) for permission in permissions]


@router.get("/{permission_id}", response_model=PermissionRead)
async def get_permission(
    permission_id: int,
    _: Annotated[User, Depends(get_current_active_user)],
    session: SessionDep,
) -> PermissionRead:
    permission = await _get_permission_or_404(session, permission_id)
    return _map_permission(permission)


@router.patch("/{permission_id}", response_model=PermissionRead)
async def update_permission(
    permission_id: int,
    payload: PermissionUpdate,
    _: Annotated[User, Depends(get_current_active_user)],
    session: SessionDep,
) -> PermissionRead:
    permission = await _get_permission_or_404(session, permission_id)

    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(permission, key, value)

    session.add(permission)
    await session.commit()
    await session.refresh(permission)
    return _map_permission(permission)


@router.delete("/{permission_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_permission(
    permission_id: int,
    _: Annotated[User, Depends(get_current_active_user)],
    session: SessionDep,
) -> None:
    permission = await _get_permission_or_404(session, permission_id)
    await session.delete(permission)
    await session.commit()
