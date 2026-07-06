from datetime import datetime

from pydantic import BaseModel, Field

class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=6, max_length=50)
    email: str = Field(max_length=255)
    nickname: str | None = Field(None, max_length=50)
    phone: str | None = Field(None, max_length=11)


class UserUpdate(BaseModel):
    nickname: str | None = Field(None, max_length=50)
    email: str | None = Field(None, max_length=255)
    phone: str | None = Field(None, max_length=11)
    avatar: str | None = Field(None, max_length=255)


class UserResetPassword(BaseModel):
    password: str = Field(min_length=6, max_length=50)


class UserAssignRoles(BaseModel):
    role_ids: list[int] = Field(min_length=1)


class UserOut(BaseModel):
    id: int
    username: str
    nickname: str | None = None
    email: str
    phone: str | None = None
    avatar: str | None = None
    status: bool
    is_superuser: bool
    last_login_at: datetime | None = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True} # 直接从ORM对象转