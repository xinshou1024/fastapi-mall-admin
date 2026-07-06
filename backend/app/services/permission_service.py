from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.models.permission import Permission
from app.core.exceptions import NotFoundException
from app.schemas.pagination import PaginationParams, create_page_data
from app.schemas.permission import PermissionCreate, PermissionUpdate
from app.core.exceptions import BadRequestException

class PermissionService:
    def __init__(self, db: Session):
        self.db = db

    def get_permission_by_id(self, permission_id: int) -> Permission | None:
        return self.db.scalar(
            select(Permission).where(Permission.id == permission_id)
        )
    
    def get_permission_by_code(self, code: str) -> Permission | None:
        return self.db.scalar(
            select(Permission).where(Permission.code == code)
        )
    
    def get_permission_or_404(self, permission_id: int) -> Permission:
        permission = self.get_permission_by_id(permission_id)

        if not permission:
            raise NotFoundException("权限不存在")
        
        return permission
    
    def check_code_exists(self, code: str, exclude_permission_id: int | None = None) -> bool:
        stmt = select(Permission.id).where(Permission.code == code)

        if exclude_permission_id is not None:
            stmt = stmt.where(Permission.id != exclude_permission_id)
        
        return self.db.scalar(stmt) is not None
    
    def get_permission_list(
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
                        Permission.name.ilike(like_keyword),
                        Permission.code.ilike(like_keyword),
                    )
                )

            count_stmt = select(func.count()).select_from(Permission)
            list_stmt = select(Permission).order_by(Permission.id.desc())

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
    
    def create_permission(self, data: PermissionCreate) -> Permission:
        if self.check_code_exists(data.code):
            raise BadRequestException("权限编码已存在")
        
        permission = Permission(
            name=data.name,
            code=data.code,
            module=data.module,
            description=data.description,
        )

        self.db.add(permission)

        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            raise BadRequestException("权限编码已存在")
        
        self.db.refresh(permission)
        return permission
    
    def update_permission(self, permission_id: int, data: PermissionUpdate) -> Permission:
        permission = self. get_permission_or_404(permission_id)
        update_data = data.model_dump(exclude_unset=True)

        if not update_data:
            raise BadRequestException("至少需要传入一个需要更新的字段")
        
        new_code = update_data.get("code")

        if new_code is not None and new_code != permission.code and self.check_code_exists(new_code, exclude_permission_id=permission.id):
            raise BadRequestException("权限编码已存在")
        
        for field, value in update_data.items():
            setattr(permission, field, value)
        
        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            raise BadRequestException("权限编码已存在")
        
        self.db.refresh(permission)
        return permission
    
    def delete_permission(self, permission_id: int) -> None:
        permission = self.get_permission_or_404(permission_id)

        self.db.delete(permission)
        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            raise BadRequestException("该权限正在被使用")