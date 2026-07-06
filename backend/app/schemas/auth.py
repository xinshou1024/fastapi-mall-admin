from datetime import datetime

from pydantic import BaseModel

class LoginRequest(BaseModel):
    """
    用户登录请求模型
    """
    username: str
    password: str

class RefreshTokenRequest(BaseModel):
    """
    刷新access_token的请求体
    """
    refresh_token: str

class TokenResponse(BaseModel):
    """
    Token响应模型
    """
    access_token: str
    refresh_token: str
    token_type: str = "bearer"

class LoginResponse(TokenResponse):
    """
    登录响应模型
    响应token和用户基本信息
    """
    user_id: int
    username: str

class LogoutRequest(BaseModel):
    refresh_token: str | None = None