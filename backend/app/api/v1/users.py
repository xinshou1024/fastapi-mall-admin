from fastapi import APIRouter, Depends, Query

from app.models.user import User
from app.schemas.role import RoleResponse
from app.schemas.user import UserAssignRoles, UserCreate, UserOut, UserResetPassword, UserUpdate
from app.schemas.response import ApiResponse, success
from app.schemas.pagination import PaginationParams, PageResponse
from app.services.user_service import UserService
from app.api.deps import get_current_user, get_pagination_params, get_user_service

router = APIRouter(
    prefix="/users",
)


@router.post("", response_model=ApiResponse[UserOut])
def user_create_api(
    data: UserCreate,
    service: UserService = Depends(get_user_service),
    current_user: User = Depends(get_current_user),
):
    user = service.create_user(data)
    return success(data=user)


@router.get("", response_model=ApiResponse[PageResponse[UserOut]])
def get_user_list_api(
    pagination: PaginationParams = Depends(get_pagination_params),
    keyword: str | None = Query(default=None),
    service: UserService = Depends(get_user_service),
    current_user: User = Depends(get_current_user),
):
    result = service.get_user_list(pagination, keyword)
    return success(data=result)


@router.get("/{user_id}", response_model=ApiResponse[UserOut])
def get_user_detail_api(
    user_id: int,
    service: UserService = Depends(get_user_service),
    current_user: User = Depends(get_current_user),
):
    user = service.get_user_or_404(user_id)
    return success(data=user)


@router.patch("/{user_id}", response_model=ApiResponse[UserOut])
def update_user_api(
    user_id: int,
    update_data: UserUpdate,
    service: UserService = Depends(get_user_service),
    current_user: User = Depends(get_current_user),
):
    user = service.update_user(user_id, update_data)
    return success(data=user)


@router.delete("/{user_id}", response_model=ApiResponse[None])
def delete_user_api(
    user_id: int,
    service: UserService = Depends(get_user_service),
    current_user: User = Depends(get_current_user),
):
    service.delete_user(user_id)
    return success(message="删除成功")

@router.patch("/{user_id}/status", response_model=ApiResponse[UserOut])
def toggle_user_status_api(
    user_id: int,
    service: UserService = Depends(get_user_service),
    current_user: User = Depends(get_current_user),
):
    user = service.toggle_user_status(user_id)
    return success(data=user, message="状态已切换")


@router.put("/{user_id}/password", response_model=ApiResponse[UserOut])
def reset_password_api(
    user_id: int,
    data: UserResetPassword,
    service: UserService = Depends(get_user_service),
    current_user: User = Depends(get_current_user),
):
    user = service.reset_password(user_id, data)
    return success(data=user, message="密码已重置")


@router.put("/{user_id}/roles", response_model=ApiResponse[UserOut])
def assign_roles_api(
    user_id: int,
    data: UserAssignRoles,
    service: UserService = Depends(get_user_service),
    current_user: User = Depends(get_current_user),
):
    user = service.assign_roles(user_id, data)
    return success(data=user, message="用户角色已分配")

@router.get("/{user_id}/roles", response_model=ApiResponse[list[RoleResponse]])
def get_user_roles_api(
    user_id: int,
    service: UserService = Depends(get_user_service),
    current_user: User = Depends(get_current_user),
):
    user = service.get_user_or_404(user_id)
    result = user.roles
    return success(data=result)

