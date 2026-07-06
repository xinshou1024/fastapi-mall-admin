from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm
from jose import JWTError

from app.models.user import User
from app.schemas.auth import LoginResponse, LogoutRequest, RefreshTokenRequest, TokenResponse
from app.schemas.user import UserOut
from app.schemas.response import ApiResponse, success
from app.services.auth_service import AuthService
from app.api.deps import get_user_service, get_current_user, oauth2_scheme
from app.utils.jwt import create_access_token, create_refresh_token, decode_access_token, decode_refresh_token
from app.utils.token_blacklist import add_token_to_blacklist, is_token_blacklisted
from app.core.exceptions import UnauthorizedException

router = APIRouter(
    prefix="/auth",
    tags=["认证"],
)


@router.post("/login", response_model=ApiResponse[LoginResponse])
def login_api(
    form_data: OAuth2PasswordRequestForm = Depends(),
    service: AuthService = Depends(get_user_service),
):
    return success(data=service.authenticate(form_data.username, form_data.password))


@router.get("/me", response_model=ApiResponse[UserOut])
def get_current_user_api(
    current_user: User = Depends(get_current_user),
):
    return success(data=current_user)


@router.post("/logout", response_model=ApiResponse[None])
def logout_user_api(
    request: LogoutRequest,
    token: str = Depends(oauth2_scheme),
    current_user: User = Depends(get_current_user),
):
    access_payload = decode_access_token(token)
    access_jti = access_payload.get("jti")
    access_exp = access_payload.get("exp")

    if access_jti and access_exp:
        add_token_to_blacklist(access_jti, access_exp)
    
    if request.refresh_token:
        try:
            refresh_payload = decode_refresh_token(request.refresh_token)

            refresh_jti = refresh_payload.get("jti")
            refresh_exp = refresh_payload.get("exp")

            if refresh_jti and refresh_exp:
                add_token_to_blacklist(refresh_jti, refresh_exp)
        except JWTError:
            pass
    
    return success(message="退出登录成功")


@router.post("/refresh", response_model=ApiResponse[TokenResponse])
def refresh_token_api(
    request: RefreshTokenRequest,
    service: AuthService = Depends(get_user_service),
):
    payload = decode_refresh_token(request.refresh_token)

    if is_token_blacklisted(payload.get("jti")):
        raise UnauthorizedException("Token 已失效")

    user = service.get_by_id(int(payload["sub"]))
    if not user or not user.status:
        raise UnauthorizedException("用户不存在或已禁用")

    return success(data={
        "access_token": create_access_token(data={"sub": str(user.id)}),
        "refresh_token": create_refresh_token(data={"sub": str(user.id)}),
        "token_type": "bearer",
    })