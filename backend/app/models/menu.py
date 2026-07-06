from sqlalchemy import String, SmallInteger, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship


from app.db.base import BaseModel

class Menu(BaseModel):
    __tablename__ = "menus"

    name: Mapped[str] = mapped_column(String(50), nullable=False, comment="菜单名称")
    path: Mapped[str] = mapped_column(String(255), nullable=False, unique=True, comment="路径")
    icon: Mapped[str | None] = mapped_column(String(100), default=None, comment="图标名称")
    parent_id: Mapped[int | None] = mapped_column(
        ForeignKey("menus.id", ondelete="CASCADE"), default=None, comment="父菜单ID,null为顶级菜单"
    )
    sort: Mapped[int] = mapped_column(default=0, index=True, comment="排序序号,越小越靠前")
    status: Mapped[int] = mapped_column(SmallInteger, nullable=False, default=1, server_default="1", comment="状态:0禁用,1启用")
    type: Mapped[str] = mapped_column(
        String(20), nullable=False, default="menu",
        comment="类型: catalog=目录, menu=菜单, button=按钮"
    )

    children: Mapped[list["Menu"]] = relationship(
        back_populates="parent",
        cascade="all, delete-orphan",
        order_by="Menu.sort",
    )

    parent: Mapped["Menu | None"] = relationship(
        "Menu",
        back_populates="children",
        remote_side="Menu.id"
    )
