from fastapi import Depends, Query
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError
from sqlalchemy.orm import Session

from app.core.exceptions import ForbiddenException, UnauthorizedException
from app.db.session import SessionLocal
from app.models.user import User
from app.schemas.pagination import PaginationParams
from app.services.auth_service import AuthService
from app.services.permission_service import PermissionService
from app.services.role_service import RoleService
from app.utils.jwt import decode_access_token
from app.utils.permission_cache import get_user_permission_codes
from app.utils.token_blacklist import is_token_blacklisted
from app.services.menu_service import MenuService

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_user_service(db: Session = Depends(get_db)) -> AuthService:
    return AuthService(db)

def get_role_service(db: Session = Depends(get_db)) -> RoleService:
    return RoleService(db)

def get_permission_service(db: Session = Depends(get_db)) -> PermissionService:
    return PermissionService(db)

def get_pagination_params(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100)
) -> PaginationParams:
    return PaginationParams(page=page, page_size=page_size)

def get_menu_service(db: Session = Depends(get_db)) -> MenuService:
    return MenuService(db)


def get_current_user(
    token: str = Depends(oauth2_scheme),
    service: AuthService = Depends(get_user_service),
) -> User:
    try:
        payload = decode_access_token(token)

        if is_token_blacklisted(payload.get("jti")):
            raise UnauthorizedException("Token 已失效")

        user_id = payload.get("sub")

        if user_id is None:
            raise UnauthorizedException()

        user_id = int(user_id)
    except (JWTError, ValueError):
        raise UnauthorizedException()

    user = service.get_by_id(user_id)

    if user is None:
        raise UnauthorizedException()

    if not user.status:
        raise ForbiddenException("用户已被禁用")

    return user

class PermissionChecker:
    """权限校验依赖工厂"""

    def __init__(self, code: str):
        self.code = code

    def __call__(
        self,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_user),
    ) -> User:
        # 超级管理员跳过权限校验
        if current_user.is_superuser:
            return current_user

        codes = get_user_permission_codes(db, current_user.id)

        if self.code not in codes:
            raise ForbiddenException(f"缺少权限: {self.code}")

        return current_user


def require_permission(code: str) -> PermissionChecker:
    """
    权限校验依赖。

    用法:
        @router.post("/users")
        def create_user(
            current_user: User = Depends(require_permission("user:create")),
        ):
            ...
    """
    return PermissionChecker(code)