from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from sqlmodel import select

from app.core.deps import SessionDep, get_current_active_user
from app.models.permission import Permission
from app.models.role import Role
from app.models.user import User
from app.schemas.role import RoleCreate, RoleRead, RoleUpdate

router = APIRouter(prefix="/roles", tags=["roles"])


def _map_role(role: Role) -> RoleRead:
    return RoleRead(
        id=role.id,
        name=role.name,
        description=role.description,
        permissions=[permission.name for permission in role.permissions],
    )


async def _load_permissions(session: AsyncSession, permission_ids: list[int]) -> list[Permission]:
    if not permission_ids:
        return []
    result = await session.execute(select(Permission).where(Permission.id.in_(permission_ids)))
    permissions = result.scalars().all()
    if len(permissions) != len(set(permission_ids)):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid permission ids")
    return list(permissions)


async def _get_role_or_404(session: AsyncSession, role_id: int) -> Role:
    result = await session.execute(
        select(Role)
        .options(selectinload(Role.permissions))
        .where(Role.id == role_id)
    )
    role = result.scalar_one_or_none()
    if role is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Role not found")
    return role


@router.post("", response_model=RoleRead, status_code=status.HTTP_201_CREATED)
async def create_role(
    payload: RoleCreate,
    _: Annotated[User, Depends(get_current_active_user)],
    session: SessionDep,
) -> RoleRead:
    existing = await session.execute(select(Role).where(Role.name == payload.name))
    if existing.scalar_one_or_none() is not None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Role name already exists")

    role = Role(name=payload.name, description=payload.description)
    role.permissions = await _load_permissions(session, payload.permission_ids)

    session.add(role)
    await session.commit()
    await session.refresh(role, attribute_names=["permissions"])
    return _map_role(role)


@router.get("", response_model=list[RoleRead])
async def list_roles(_: Annotated[User, Depends(get_current_active_user)], session: SessionDep) -> list[RoleRead]:
    result = await session.execute(select(Role).options(selectinload(Role.permissions)))
    roles = result.scalars().unique().all()
    return [_map_role(role) for role in roles]


@router.get("/{role_id}", response_model=RoleRead)
async def get_role(
    role_id: int,
    _: Annotated[User, Depends(get_current_active_user)],
    session: SessionDep,
) -> RoleRead:
    role = await _get_role_or_404(session, role_id)
    return _map_role(role)


@router.patch("/{role_id}", response_model=RoleRead)
async def update_role(
    role_id: int,
    payload: RoleUpdate,
    _: Annotated[User, Depends(get_current_active_user)],
    session: SessionDep,
) -> RoleRead:
    role = await _get_role_or_404(session, role_id)
    data = payload.model_dump(exclude_unset=True)

    permission_ids = data.pop("permission_ids", None)
    for key, value in data.items():
        setattr(role, key, value)

    if permission_ids is not None:
        role.permissions = await _load_permissions(session, permission_ids)

    session.add(role)
    await session.commit()
    await session.refresh(role, attribute_names=["permissions"])
    return _map_role(role)


@router.delete("/{role_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_role(
    role_id: int,
    _: Annotated[User, Depends(get_current_active_user)],
    session: SessionDep,
) -> None:
    role = await _get_role_or_404(session, role_id)
    await session.delete(role)
    await session.commit()
