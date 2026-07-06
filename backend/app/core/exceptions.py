from typing import Any

from fastapi import status

from app.core import error_codes


class BusinessException(Exception):
    """业务异常基类"""

    def __init__(
        self,
        message: str = "系统异常",
        code: int = error_codes.SYSTEM_ERROR,
        status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR,
        data: Any = None,
    ):
        self.code = code
        self.message = message
        self.status_code = status_code
        self.data = data
        super().__init__(self.message)



class BadRequestException(BusinessException):
    """请求参数校验失败"""

    def __init__(self, message: str = "请求参数错误", data: Any = None):
        super().__init__(
            message=message,
            code=error_codes.BAD_REQUEST,
            status_code=status.HTTP_400_BAD_REQUEST,
            data=data,
        )


class UnauthorizedException(BusinessException):
    """未登录或 token 无效"""

    def __init__(self, message: str = "未登录或 token 无效", data: Any = None):
        super().__init__(
            message=message,
            code=error_codes.UNAUTHORIZED,
            status_code=status.HTTP_401_UNAUTHORIZED,
            data=data,
        )


class LoginFailedException(BusinessException):
    """用户名或密码错误"""

    def __init__(self, message: str = "用户名或密码错误", data: Any = None):
        super().__init__(
            message=message,
            code=error_codes.LOGIN_FAILED,
            status_code=status.HTTP_401_UNAUTHORIZED,
            data=data,
        )


class ForbiddenException(BusinessException):
    """无权限"""

    def __init__(self, message: str = "没有权限", data: Any = None):
        super().__init__(
            message=message,
            code=error_codes.FORBIDDEN,
            status_code=status.HTTP_403_FORBIDDEN,
            data=data,
        )


class NotFoundException(BusinessException):
    """资源不存在"""

    def __init__(self, message: str = "资源不存在", data: Any = None):
        super().__init__(
            message=message,
            code=error_codes.NOT_FOUND,
            status_code=status.HTTP_404_NOT_FOUND,
            data=data,
        )


class ConflictException(BusinessException):
    """数据冲突（如重复注册、状态冲突）"""

    def __init__(self, message: str = "数据冲突", data: Any = None):
        super().__init__(
            message=message,
            code=error_codes.CONFLICT,
            status_code=status.HTTP_409_CONFLICT,
            data=data,
        )



class SystemException(BusinessException):
    """系统内部异常"""

    def __init__(self, message: str = "系统内部错误", data: Any = None):
        super().__init__(
            message=message,
            code=error_codes.SYSTEM_ERROR,
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            data=data,
        )

class LockAcquireException(BusinessException):
    """分布式锁获取失败"""

    def __init__(self, message: str = "资源繁忙，请稍后重试", data: Any = None):
        super().__init__(
            message=message,
            code=error_codes.LOCK_ACQUIRE_FAILED,
            status_code=status.HTTP_409_CONFLICT,
            data=data,
        )
