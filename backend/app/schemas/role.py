from datetime import datetime
from enum import IntEnum

from pydantic import BaseModel, ConfigDict, Field

class RoleStatus(IntEnum):
    DISABLE = 0
    ENABLE = 1

class RoleCreate(BaseModel):
    name: str = Field(min_length=2, max_length=50)
    code: str = Field(min_length=2, max_length=50, pattern=r"^[a-z][a-z0-9_]*$")
    description: str | None = Field(default=None, max_length=255)
    status: RoleStatus = Field(default=RoleStatus.ENABLE)


class RoleUpdate(BaseModel):
    name: str | None = Field(None, min_length=2, max_length=50)
    code: str | None = Field(
        None,
        min_length=2,
        max_length=50,
        pattern=r"^[a-z][a-z0-9_]*$",
    )
    description: str | None = Field(None, max_length=255)
    status: RoleStatus | None = None


class RoleResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    code: str
    description: str | None
    status: RoleStatus
    created_at: datetime
    updated_at: datetime

class RoleAssignPermissions(BaseModel):
    permission_ids: list[int] = Field(min_length=1)
