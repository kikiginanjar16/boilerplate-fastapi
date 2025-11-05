"""Expose SQLModel models for metadata discovery."""

from app.models.item import Item  # noqa: F401
from app.models.links import RolePermissionLink, UserRoleLink  # noqa: F401
from app.models.menu import Menu  # noqa: F401
from app.models.permission import Permission  # noqa: F401
from app.models.role import Role  # noqa: F401
from app.models.user import User  # noqa: F401
