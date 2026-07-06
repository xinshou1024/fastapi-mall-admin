from typing import TYPE_CHECKING

from sqlalchemy import String, SmallInteger
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.role_permission import role_permissions
from app.models.user_role import user_role

if TYPE_CHECKING:
    from app.models.permission import Permission
    from app.models.user import User


from app.db.base import BaseModel

class Role(BaseModel):
    __tablename__ = "roles"

    name: Mapped[str] = mapped_column(String(50), nullable=False, comment="角色名称")
    code: Mapped[str] = mapped_column(String(50), nullable=False, unique=True, index=True, comment="角色编码")
    description: Mapped[str | None] = mapped_column(String(255), nullable=True, comment="角色描述")
    status: Mapped[int] = mapped_column(SmallInteger, nullable=False, default=1, server_default="1", comment="状态:0禁用,1启用")
    
    permissions: Mapped[list["Permission"]] = relationship(
        secondary=role_permissions,
        back_populates="roles",
    )

    users: Mapped[list["User"]] = relationship(
        secondary=user_role,
        back_populates="roles",
    )