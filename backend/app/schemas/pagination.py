from typing import Generic, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")

class PaginationParams(BaseModel):
    """
    分页查询参数
    """
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=10, ge=1, le=100)

    @property
    def offset(self) -> int:
        """
        SQL 查询偏移量
        """
        return (self.page - 1) * self.page_size
    
class PageResponse(BaseModel, Generic[T]):
    """
    分页响应数据结构
    """
    items: list[T] = Field(default_factory=list)

    total: int
    page: int
    page_size: int
    pages: int
    
    has_next: bool
    has_prev: bool

def create_page_data(
    items: list[T],
    total: int,
    page: int,
    page_size: int,
) -> PageResponse[T]:
    """
    创建分页响应数据
    """
    pages = (total + page_size - 1) // page_size

    return PageResponse[T](
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        pages=pages,
        has_next=page < pages,
        has_prev=page > 1
    )