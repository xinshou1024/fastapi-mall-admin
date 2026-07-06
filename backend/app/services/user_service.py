from datetime import datetime, timezone

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.utils.permission_cache import clear_user_permission_cache
from app.core.exceptions import BadRequestException, NotFoundException
from app.models.role import Role
from app.models.user import User
from app.schemas.pagination import PaginationParams, create_page_data
from app.schemas.user import UserCreate, UserUpdate, UserResetPassword, UserAssignRoles
from app.utils.security import hash_password

class UserService:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, user_id: int) -> User | None:
        return self.db.scalars(select(User).where(User.id == user_id)).first()

    def get_by_username(self, username: str) -> User | None:
        return self.db.scalars(select(User).where(User.username == username)).first()

    def get_by_email(self, email: str) -> User | None:
        return self.db.scalars(select(User).where(User.email == email)).first()
    
    def get_user_or_404(self, user_id: int) -> User:
        user = self.get_by_id(user_id)

        if user is None:
            raise NotFoundException("用户不存在")
        
        return user
    
    def get_user_list(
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
                    User.username.ilike(like_keyword),
                    User.nickname.ilike(like_keyword),
                )
            )

        count_stmt = select(func.count()).select_from(User)
        list_stmt = select(User).order_by(User.id.desc())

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
    
    def create_user(self, data: UserCreate) -> User:
        if self.get_by_username(data.username):
            raise BadRequestException("用户名已存在")
        if self.get_by_email(data.email):
            raise BadRequestException("邮箱已被占用")

        user = User(
            username=data.username,
            password_hash=hash_password(data.password),
            email=data.email,
        )

        self.db.add(user)

        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            raise BadRequestException("用户已存在")

        self.db.refresh(user)
        return user

    def update_user(self, user_id: int, data: UserUpdate) -> User:
        user = self.get_user_or_404(user_id)
        update_data = data.model_dump(exclude_unset=True)

        if not update_data:
            raise BadRequestException("至少需要传入一个需要更新的字段")

        new_email = update_data.get("email")
        if new_email is not None and new_email != user.email:
            if self.get_by_email(new_email):
                raise BadRequestException("邮箱已被占用")

        for field, value in update_data.items():
            setattr(user, field, value)

        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            raise BadRequestException("数据冲突")

        self.db.refresh(user)
        return user

    def delete_user(self, user_id: int) -> None:
        user = self.get_user_or_404(user_id)
        self.db.delete(user)
        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            raise BadRequestException("该用户存在关联数据，无法删除")

    def toggle_user_status(self, user_id: int) -> User:
        user = self.get_user_or_404(user_id)
        user.status = not user.status

        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            raise BadRequestException("操作失败")

        self.db.refresh(user)
        return user

    def reset_password(self, user_id: int, data: UserResetPassword) -> User:
        user = self.get_user_or_404(user_id)
        user.password_hash = hash_password(data.password)

        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            raise BadRequestException("操作失败")

        self.db.refresh(user)
        return user

    def assign_roles(self, user_id: int, data: UserAssignRoles) -> User:
        user = self.get_user_or_404(user_id)

        roles = self.db.scalars(select(Role).where(Role.id.in_(data.role_ids))).all()
        if len(roles) != len(data.role_ids):
            raise NotFoundException("部分角色不存在")

        # 先清,这里直接替换也是一样的
        # user.roles = []
        # self.db.flush()
        # 后设
        user.roles = list(roles)
        self.db.commit()
        self.db.refresh(user)

        clear_user_permission_cache(user_id)
        return user

