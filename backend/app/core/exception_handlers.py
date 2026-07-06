import logging

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.error_codes import BAD_REQUEST, FORBIDDEN, NOT_FOUND, SYSTEM_ERROR, UNAUTHORIZED
from app.core.exceptions import BusinessException
from app.schemas.response import error

logger = logging.getLogger(__name__)


def register_exception_handlers(app: FastAPI):
    """注册全局异常处理器"""

    @app.exception_handler(BusinessException)
    async def business_exception_handler(request: Request, exc: BusinessException):
        return JSONResponse(
            status_code=exc.status_code,
            content=error(code=exc.code, message=exc.message, data=exc.data),
        )

    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(request: Request, exc: StarletteHTTPException):
        _code_map = {
            401: UNAUTHORIZED,
            403: FORBIDDEN,
            404: NOT_FOUND,
            405: BAD_REQUEST,
            422: BAD_REQUEST,
        }
        message = exc.detail
        if message == "Not authenticated":
            message = "未登录或 Token 缺失"

        return JSONResponse(
            status_code=exc.status_code,
            content=error(code=_code_map.get(exc.status_code, exc.status_code), message=message),
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            content=error(code=BAD_REQUEST, message="请求参数校验失败", data=exc.errors()),
        )

    @app.exception_handler(SQLAlchemyError)
    async def sqlalchemy_exception_handler(request: Request, exc: SQLAlchemyError):
        logger.exception("数据库异常")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=error(code=SYSTEM_ERROR, message="数据库操作失败"),
        )

    @app.exception_handler(Exception)
    async def global_exception_handler(request: Request, exc: Exception):
        logger.exception("未捕获的异常")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=error(code=SYSTEM_ERROR, message="服务器内部错误"),
        )
