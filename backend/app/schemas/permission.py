from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

class PermissionCreate(BaseModel):
    name: str = Field(min_length=2, max_length=50, description="权限名称")
    code: str = Field(
        min_length=2,
        max_length=100,
        pattern=r"^[a-z][a-z0-9_]*:[a-z][a-z0-9_]*$",
        description="权限编码,例如role:create",
    )
    module: str = Field(
        min_length=2,
        max_length=50,
        pattern=r"^[a-z][a-z0-9_]*$",
        description="所属模块,例如role,user,order",
    )
    description: str | None = Field(None, max_length=255)


class PermissionUpdate(BaseModel):
    name: str | None = Field(None, min_length=2, max_length=50)
    code: str | None = Field(
        None,
        min_length=2,
        max_length=100,
        pattern=r"^[a-z][a-z0-9_]*:[a-z][a-z0-9_]*$",
    )
    module: str | None = Field(None, min_length=2, max_length=50, pattern=r"^[a-z][a-z0-9_]*$")
    description: str | None = Field(None, max_length=255)


class PermissionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    code: str
    module: str
    description: str | None = None
    created_at: datetime
    updated_at: datetime