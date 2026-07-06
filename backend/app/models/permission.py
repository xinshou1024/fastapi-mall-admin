from typing import TYPE_CHECKING

from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String

from app.db.base import BaseModel
from app.models.role_permission import role_permissions

if TYPE_CHECKING:
    from app.models.role import Role

class Permission(BaseModel):
    __tablename__ = "permissions"

    name: Mapped[str] = mapped_column(String(50), nullable=False)
    code: Mapped[str] = mapped_column(String(100), nullable=False, unique=True, index=True, comment="权限编码")
    module: Mapped[str] = mapped_column(String(50), nullable=False, index=True, comment="所属模块")
    description: Mapped[str | None] = mapped_column(String(255), nullable=True, comment="权限描述")
    
    roles: Mapped[list["Role"]] = relationship(
        secondary=role_permissions,
        back_populates="permissions",
    )