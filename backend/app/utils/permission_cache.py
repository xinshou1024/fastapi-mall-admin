"""权限缓存：缓存用户权限码，权限变更时清除"""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.permission import Permission
from app.models.role import Role
from app.models.user import User
from app.utils import cache as cache_util

PERMISSION_CACHE_PREFIX = "user:permissions:"
PERMISSION_CACHE_TTL = 300  # 5 分钟


def _load_user_permission_codes(db: Session, user_id: int) -> list[str]:
    """从数据库加载用户的权限码列表"""
    stmt = (
        select(Permission.code)
        .select_from(User)
        .join(User.roles)
        .join(Role.permissions)
        .where(User.id == user_id, Role.status == 1)
    )
    return list(db.scalars(stmt).all())


def get_user_permission_codes(db: Session, user_id: int) -> list[str]:
    """获取用户权限码（先查缓存，未命中则查库并写入缓存）"""
    cache_key = f"{PERMISSION_CACHE_PREFIX}{user_id}"
    cached = cache_util.get(cache_key)
    if cached is not None:
        return cached

    codes = _load_user_permission_codes(db, user_id)
    cache_util.set(cache_key, codes, ttl=PERMISSION_CACHE_TTL)
    return codes


def clear_user_permission_cache(user_id: int) -> None:
    """清除单个用户的权限缓存"""
    cache_util.delete(f"{PERMISSION_CACHE_PREFIX}{user_id}")


def clear_role_permission_cache(db: Session, role_id: int) -> None:
    """清除拥有该角色的所有用户的权限缓存"""
    user_ids = db.scalars(
        select(User.id).select_from(Role).join(Role.users).where(Role.id == role_id)
    ).all()
    for uid in user_ids:
        clear_user_permission_cache(uid)
