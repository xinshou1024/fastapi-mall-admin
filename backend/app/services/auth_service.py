from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import LoginFailedException
from app.utils.jwt import create_access_token, create_refresh_token
from app.utils.security import verify_password
from app.models.user import User


class AuthService:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, user_id: int) -> User | None:
        return self.db.scalars(select(User).where(User.id == user_id)).first()

    def get_by_username(self, username: str) -> User | None:
        return self.db.scalars(select(User).where(User.username == username)).first()

    def get_by_email(self, email: str) -> User | None:
        return self.db.scalars(select(User).where(User.email == email)).first()

    def authenticate(self, username: str, password: str) -> dict:
        user = self.get_by_username(username)
        if user is None:
            raise LoginFailedException()

        if not verify_password(password, user.password_hash):
            raise LoginFailedException()

        if not user.status:
            raise LoginFailedException("用户已被禁用")

        # 更新最后登录时间
        user.last_login_at = datetime.now(timezone.utc)
        self.db.commit()

        return {
            "access_token": create_access_token(data={"sub": str(user.id)}),
            "refresh_token": create_refresh_token(data={"sub": str(user.id)}),
            "token_type": "bearer",
            "user_id": user.id,
            "username": user.username,
        }
    
    def create_superuser_if_not_exists(self):
        from app.core.config import settings
        from app.utils.security import hash_password

        existing = self.get_by_username(settings.FIRST_SUPERUSER_USERNAME)
        if existing:
            return
        
        admin = User(
            username=settings.FIRST_SUPERUSER_USERNAME,
            password_hash=hash_password(settings.FIRST_SUPERUSER_PASSWORD),
            email=settings.FIRST_SUPERUSER_EMAIL,
            nickname="管理员",
            is_superuser=True,
        )

        self.db.add(admin)
        self.db.commit()