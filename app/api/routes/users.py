from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from sqlmodel import select

from app.core.deps import SessionDep, get_current_active_user
from app.core.security import get_password_hash
from app.models.role import Role
from app.models.user import User
from app.schemas.user import UserCreate, UserRead, UserUpdate

router = APIRouter(prefix="/users", tags=["users"])


def _map_user(user: User) -> UserRead:
    return UserRead(
        id=user.id,
        email=user.email,
        is_active=user.is_active,
        roles=[role.name for role in user.roles],
    )


async def _load_roles(session: AsyncSession, role_ids: list[int]) -> list[Role]:
    if not role_ids:
        return []
    result = await session.execute(select(Role).where(Role.id.in_(role_ids)))
    roles = result.scalars().all()
    if len(roles) != len(set(role_ids)):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid role ids")
    return list(roles)


async def _get_user_or_404(session: AsyncSession, user_id: int) -> User:
    result = await session.execute(
        select(User)
        .options(selectinload(User.roles))
        .where(User.id == user_id)
    )
    user = result.scalar_one_or_none()
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user


@router.post("", response_model=UserRead, status_code=status.HTTP_201_CREATED)
async def create_user(payload: UserCreate, session: SessionDep) -> UserRead:
    existing = await session.execute(select(User).where(User.email == payload.email))
    if existing.scalar_one_or_none() is not None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")

    user = User(
        email=payload.email,
        hashed_password=get_password_hash(payload.password),
        is_active=payload.is_active,
    )
    user.roles = await _load_roles(session, payload.role_ids)

    session.add(user)
    await session.commit()
    await session.refresh(user, attribute_names=["roles"])
    return _map_user(user)


@router.get("", response_model=list[UserRead])
async def list_users(_: Annotated[User, Depends(get_current_active_user)], session: SessionDep) -> list[UserRead]:
    result = await session.execute(select(User).options(selectinload(User.roles)))
    users = result.scalars().unique().all()
    return [_map_user(user) for user in users]


@router.get("/{user_id}", response_model=UserRead)
async def get_user(
    user_id: int,
    _: Annotated[User, Depends(get_current_active_user)],
    session: SessionDep,
) -> UserRead:
    user = await _get_user_or_404(session, user_id)
    return _map_user(user)


@router.patch("/{user_id}", response_model=UserRead)
async def update_user(
    user_id: int,
    payload: UserUpdate,
    _: Annotated[User, Depends(get_current_active_user)],
    session: SessionDep,
) -> UserRead:
    user = await _get_user_or_404(session, user_id)
    data = payload.model_dump(exclude_unset=True)

    role_ids = data.pop("role_ids", None)
    password = data.pop("password", None)

    for key, value in data.items():
        setattr(user, key, value)

    if password is not None:
        user.hashed_password = get_password_hash(password)

    if role_ids is not None:
        user.roles = await _load_roles(session, role_ids)

    session.add(user)
    await session.commit()
    await session.refresh(user, attribute_names=["roles"])
    return _map_user(user)


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: int,
    _: Annotated[User, Depends(get_current_active_user)],
    session: SessionDep,
) -> None:
    user = await _get_user_or_404(session, user_id)
    await session.delete(user)
    await session.commit()
