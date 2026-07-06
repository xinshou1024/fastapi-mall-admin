from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.core.exceptions import BadRequestException, NotFoundException
from app.models.menu import Menu
from app.schemas.pagination import PaginationParams, create_page_data
from app.schemas.menu import MenuCreate, MenuUpdate

class MenuService:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, menu_id: int) -> Menu | None:
        return self.db.scalars(select(Menu).where(Menu.id == menu_id)).first()

    def get_by_path(self, path: str) -> Menu | None:
        return self.db.scalars(select(Menu).where(Menu.path == path)).first()
    
    def get_menu_or_404(self, menu_id: int) -> Menu:
        menu = self.get_by_id(menu_id)

        if menu is None:
            raise NotFoundException("菜单不存在")
        
        return menu
    
    def menu_path_exists(
            self,
            path: str,
            exclude_menu_id: int | None = None,
    ) -> bool:
        stmt = select(Menu.id).where(Menu.path == path)

        if exclude_menu_id is not None:
            stmt = stmt.where(Menu.id != exclude_menu_id)
        
        return self.db.scalar(stmt) is not None
    
    def get_menu_list(
        self, 
        pagination: PaginationParams | None = None, 
        keyword: str | None = None,
    ):
        pagination = pagination or PaginationParams()
        keyword = keyword.strip() if keyword else None
        
        conditions = []
        if keyword:
            like_keyword = f"%{keyword}%"
            conditions.append(
                or_(
                    Menu.name.ilike(like_keyword),
                    Menu.path.ilike(like_keyword),
                )
            )

        count_stmt = select(func.count()).select_from(Menu)
        list_stmt = select(Menu).order_by(Menu.id.desc())

        if conditions:
            count_stmt = count_stmt.where(*conditions)
            list_stmt = list_stmt.where(*conditions)
            
        list_stmt = list_stmt.offset(pagination.offset).limit(pagination.page_size)

        total = self.db.scalar(count_stmt) or 0

        items = list(self.db.scalars(list_stmt).all())

        return create_page_data(
            items=items,
            total=total,
            page=pagination.page,
            page_size=pagination.page_size,
        )
    
    def create_menu(self, data: MenuCreate) -> Menu:
        if self.get_by_path(data.path):
            raise BadRequestException("菜单路径已存在")

        menu = Menu(
            name=data.name,
            path=data.path,
            icon=data.icon,
            parent_id=data.parent_id,
            sort=data.sort,
            status=data.status,
            type=data.type
        )

        self.db.add(menu)

        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            raise BadRequestException("菜单已存在")

        self.db.refresh(menu)
        return menu

    def update_menu(self, menu_id: int, data: MenuUpdate) -> Menu:
        menu = self.get_menu_or_404(menu_id)
        update_data = data.model_dump(exclude_unset=True)

        if not update_data:
            raise BadRequestException("至少需要传入一个需要更新的字段")

        new_path = update_data.get("path")
        if new_path is not None and new_path != menu.path:
            if self.menu_path_exists(new_path, menu_id):
                raise BadRequestException("菜单路径已被使用")

        for field, value in update_data.items():
            setattr(menu, field, value)

        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            raise BadRequestException("数据冲突")

        self.db.refresh(menu)
        return menu

    def delete_menu(self, menu_id: int) -> None:
        menu = self.get_menu_or_404(menu_id)
        self.db.delete(menu)
        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            raise BadRequestException("该菜单存在关联数据，无法删除")
        
    def build_menu_tree(self, menus: list[Menu]) -> list[dict]:
        menu_map: dict[int, dict] = {}

        for menu in menus:
            menu_map[menu.id] = {
                "id": menu.id,
                "name": menu.name,
                "path": menu.path,
                "icon": menu.icon,
                "parent_id": menu.parent_id,
                "sort": menu.sort,
                "status": menu.status,
                "type": menu.type,
                "children": [],
            }

        tree: list[dict] = []

        for menu in menus:
            node = menu_map[menu.id]
            if menu.parent_id is None:
                tree.append(node)
            else:
                parent = menu_map.get(menu.parent_id)
                if parent:
                    parent["children"].append(node)
                else:
                    tree.append(node)

        return tree
    
    def get_menu_tree(
        self,
        *,
        only_enabled: bool = True,
        include_buttons: bool = False,
    ) -> list[dict]:
        """
        获取菜单树
        """
        stmt = select(Menu)

        if only_enabled:
            stmt = stmt.where(Menu.status == 1)

        if not include_buttons:
            stmt = stmt.where(Menu.type != "button")

        stmt = stmt.order_by(Menu.sort.asc(), Menu.id.asc())
        menus = self.db.scalars(stmt).all()

        return self.build_menu_tree(list(menus))
