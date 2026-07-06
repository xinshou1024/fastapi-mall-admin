"""
种子数据：
- 预定义权限（所有模块的 CRUD 权限）
- 预定义角色（超级管理员、运营编辑、只读查看者）
- 角色-权限关联
- 幂等：已存在则跳过
"""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.permission import Permission
from app.models.role import Role

# ———————————————————— 权限定义 ————————————————————

PERMISSION_SEEDS = [
    # (name, code, module)
    ("用户查看",   "user:read",     "user"),
    ("用户创建",   "user:create",   "user"),
    ("用户更新",   "user:update",   "user"),
    ("用户删除",   "user:delete",   "user"),
    ("角色查看",   "role:read",     "role"),
    ("角色创建",   "role:create",   "role"),
    ("角色更新",   "role:update",   "role"),
    ("角色删除",   "role:delete",   "role"),
    ("权限查看",   "permission:read",   "permission"),
    ("权限创建",   "permission:create", "permission"),
    ("权限更新",   "permission:update", "permission"),
    ("权限删除",   "permission:delete", "permission"),
]

# ———————————————————— 角色定义 ————————————————————

ROLE_SEEDS = [
    # (name, code, description)
    ("超级管理员", "super_admin",  "拥有所有权限"),
    ("运营编辑",   "editor",       "用户和角色的读写权限"),
    ("只读查看者", "viewer",       "只能查看，不可修改"),
]

# ——————————————————— 角色-权限映射 ——————————————————

ROLE_PERMISSION_MAP = {
    "super_admin": [p[1] for p in PERMISSION_SEEDS],  # 全部权限
    "editor": [
        "user:read", "user:create", "user:update",
        "role:read", "role:create", "role:update",
        "permission:read",
    ],
    "viewer": [
        "user:read", "role:read", "permission:read",
    ],
}


def init_seed_data(db: Session) -> None:
    """幂等初始化种子数据"""

    # 1. 初始化权限
    permission_map: dict[str, Permission] = {}
    for name, code, module in PERMISSION_SEEDS:
        existing = db.scalars(select(Permission).where(Permission.code == code)).first()
        if existing:
            permission_map[code] = existing
        else:
            perm = Permission(name=name, code=code, module=module)
            db.add(perm)
            permission_map[code] = perm
    db.commit()

    # 2. 初始化角色
    for name, code, description in ROLE_SEEDS:
        existing = db.scalars(select(Role).where(Role.code == code)).first()
        if existing:
            continue
        role = Role(name=name, code=code, description=description, status=1)
        # 先获得角色拥有的权限名,然后通过权限名获得Permission对象,然后将获取到的Permission对象列表设置成Role对象的权限
        role.permissions = [permission_map[c] for c in ROLE_PERMISSION_MAP[code]]
        db.add(role)
    db.commit()
