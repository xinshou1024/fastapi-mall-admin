from fastapi import APIRouter

from app.api.v1 import auth, permissions, roles, users, menus

router = APIRouter()

router.include_router(auth.router, tags=["认证"])
router.include_router(roles.router, tags=["角色管理"])
router.include_router(permissions.router, tags=["权限管理"])
router.include_router(users.router, tags=["用户管理"])
router.include_router(menus.router, tags=["菜单管理"])
