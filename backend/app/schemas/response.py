from typing import Any, Generic, TypeVar

from pydantic import BaseModel

from app.core import error_codes

# 定义泛型变量,这一代表任意数据类型
T = TypeVar("T")

class ApiResponse(BaseModel, Generic[T]):
    """
    统一响应模型
    """
    code: int = error_codes.SUCCESS
    message: str = 'success'
    data: T | None = None

def success(data: Any = None, message: str = 'success'):
    """
    统一的成功响应
    """
    return ApiResponse(code=error_codes.SUCCESS, message=message, data=data).model_dump()

def error(code: int = error_codes.SYSTEM_ERROR, message: str = 'error', data: Any = None):
    """
    统一失败响应
    """
    return ApiResponse(code=code, message=message, data=data).model_dump()