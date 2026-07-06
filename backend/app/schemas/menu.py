
from enum import IntEnum
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

MenuType = Literal["catalog", "menu", "button"]

class MenuStatus(IntEnum):
    DISABLE = 0
    ENABLE = 1

class MenuBase(BaseModel):
    name: str = Field(..., max_length=50)
    path: str = Field(..., max_length=255)
    icon: str | None = Field(None, max_length=100)
    parent_id: int | None = Field(None)
    sort: int = Field(0)
    status: MenuStatus = Field(default=MenuStatus.ENABLE)
    type: MenuType = Field("menu")

class MenuCreate(MenuBase):
    pass


class MenuUpdate(BaseModel):
    name: str | None = Field(None, min_length=2, max_length=50)
    path: str | None = Field(None, min_length=2, max_length=255)
    icon: str | None = Field(None, min_length=1, max_length=100)
    parent_id: int | None = None
    sort: int | None = None
    status: MenuStatus | None = None
    type: MenuType | None = None


class MenuResponse(MenuBase):
    id: int
    model_config = ConfigDict(from_attributes=True)

class MenuTreeResponse(MenuResponse):
    children: list["MenuTreeResponse"] = Field(default_factory=list)