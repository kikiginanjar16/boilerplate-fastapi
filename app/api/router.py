from fastapi import APIRouter

from app.api.routes import auth, items, menus, permissions, roles, users

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(roles.router)
api_router.include_router(permissions.router)
api_router.include_router(menus.router)
api_router.include_router(items.router)
