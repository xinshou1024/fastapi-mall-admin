from datetime import datetime, timedelta, timezone
import uuid

from jose import JWTError, jwt

from app.core.config import settings


def _create_token(data: dict, delta: timedelta, token_type: str) -> str:
    to_encode = data.copy()
    to_encode.update(
        {
            "exp": datetime.now(timezone.utc) + delta, 
            "type": token_type,
            "jti": str(uuid.uuid4())
        }
    )
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def _decode_token(token: str, expected_type: str) -> dict:
    payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
    if payload.get("type") != expected_type:
        raise JWTError(f"Token 类型错误，期望 {expected_type}")
    return payload


def create_access_token(data: dict) -> str:
    """创建 Access Token，data 需包含 {"sub": user_id}"""
    return _create_token(data, timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES), "access")


def decode_access_token(token: str) -> dict:
    """解码 Access Token"""
    return _decode_token(token, "access")


def create_refresh_token(data: dict) -> str:
    """创建 Refresh Token"""
    return _create_token(data, timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS), "refresh")


def decode_refresh_token(token: str) -> dict:
    """解码 Refresh Token"""
    return _decode_token(token, "refresh")
