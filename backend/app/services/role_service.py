
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.models.role import Role
from app.schemas.role import RoleCreate, RoleUpdate, RoleAssignPermissions
from app.schemas.pagination import PaginationParams, create_page_data
from app.core.exceptions import BadRequestException, NotFoundException
from app.models.permission import Permission
from app.utils.permission_cache import clear_role_permission_cache

class RoleService:
    def __init__(self, db: Session):
        self.db = db
    
    def get_role_by_id(self, role_id: int) -> Role | None:
        return self.db.get(Role, role_id)
    
    def get_role_or_404(self, role_id: int) -> Role:
        role = self.get_role_by_id(role_id)

        if role is None:
            raise NotFoundException("角色不存在")
        
        return role
    
    def get_role_by_code(self, code: str) -> Role | None:
        return self.db.scalar(
            select(Role).where(Role.code == code)
        )
    
    def role_code_exists(
            self,
            code: str,
            exclude_role_id: int | None = None,
    ) -> bool:
        stmt = select(Role.id).where(Role.code == code)

        if exclude_role_id is not None:
            stmt = stmt.where(Role.id != exclude_role_id)
        
        return self.db.scalar(stmt) is not None
    
    def get_role_list(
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
                    Role.name.ilike(like_keyword),
                    Role.code.ilike(like_keyword),
                )
            )

        count_stmt = select(func.count()).select_from(Role)
        list_stmt = select(Role).order_by(Role.id.desc())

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

    def create_role(self, data: RoleCreate) -> Role:
        if self.role_code_exists(data.code):
            raise BadRequestException("角色编码已存在")
        
        role = Role(
            name=data.name,
            code=data.code,
            description=data.description,
            status=data.status,
        )

        self.db.add(role)

        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            raise BadRequestException("角色编码已存在")

        self.db.refresh(role)
        return role
    
    def update_role(self, role_id: int, data: RoleUpdate) -> Role:
        role = self.get_role_or_404(role_id)
        update_data = data.model_dump(exclude_unset=True)

        if not update_data:
            raise BadRequestException("至少需要传入一个需要更新的字段")

        new_code = update_data.get("code")

        if new_code is not None and new_code != role.code and self.role_code_exists(new_code, exclude_role_id=role.id):
            raise BadRequestException("角色编码已存在")
        
        for field, value in update_data.items():
            setattr(role, field, value)
        
        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            raise BadRequestException("角色编码已存在")

        self.db.refresh(role)
        return role
    
    def delete_role(self, role_id: int) -> None:
        role = self.get_role_or_404(role_id)
        
        self.db.delete(role)
        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            raise BadRequestException("该角色正在被使用, 不能删除")
        
    def assign_permissions(self, role_id: int, data: RoleAssignPermissions) -> Role:
        role = self.get_role_or_404(role_id)

        permissions = self.db.scalars(select(Permission).where(Permission.id.in_(data.permission_ids))).all()
        if len(permissions) != len(data.permission_ids):
            raise NotFoundException("部分权限不存在")

        # 先清,这里直接替换也是一样的
        # role.permissions = []
        # self.db.flush()
        # 后设
        role.permissions = list(permissions)
        self.db.commit()
        self.db.refresh(role)

        # 清除拥有该角色的所有用户的权限缓存
        clear_role_permission_cache(self.db, role_id)

        return role
