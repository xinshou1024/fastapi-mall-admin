from fastapi import APIRouter, Depends, Query

from app.models.user import User
from app.schemas.role import RoleResponse, RoleCreate, RoleUpdate
from app.schemas.response import ApiResponse, success
from app.schemas.pagination import PaginationParams, PageResponse
from app.services.role_service import RoleService
from app.api.deps import get_current_user, get_role_service, get_pagination_params
from app.schemas.permission import PermissionResponse
from app.schemas.role import RoleAssignPermissions

router = APIRouter(
    prefix="/roles",
)


@router.post("", response_model=ApiResponse[RoleResponse])
def role_create_api(
    data: RoleCreate,
    service: RoleService = Depends(get_role_service),
    current_user: User = Depends(get_current_user),
):
    role = service.create_role(data)
    return success(data=role)


@router.get("", response_model=ApiResponse[PageResponse[RoleResponse]])
def get_role_list_api(
    pagination: PaginationParams = Depends(get_pagination_params),
    keyword: str | None = Query(default=None),
    service: RoleService = Depends(get_role_service),
    current_user: User = Depends(get_current_user),
):
    result = service.get_role_list(pagination, keyword)
    return success(data=result)


@router.get("/{role_id}", response_model=ApiResponse[RoleResponse])
def get_role_detail_api(
    role_id: int,
    service: RoleService = Depends(get_role_service),
    current_user: User = Depends(get_current_user),
):
    role = service.get_role_or_404(role_id)
    return success(data=role)


@router.patch("/{role_id}", response_model=ApiResponse[RoleResponse])
def update_role_api(
    role_id: int,
    update_data: RoleUpdate,
    service: RoleService = Depends(get_role_service),
    current_user: User = Depends(get_current_user),
):
    role = service.update_role(role_id, update_data)
    return success(data=role)


@router.delete("/{role_id}", response_model=ApiResponse[None])
def delete_role_api(
    role_id: int,
    service: RoleService = Depends(get_role_service),
    current_user: User = Depends(get_current_user),
):
    service.delete_role(role_id)
    return success(message="删除成功")

@router.put("/{role_id}/permissions", response_model=ApiResponse[list[PermissionResponse]])
def assign_role_permissions_api(
    role_id: int,
    data: RoleAssignPermissions,
    service: RoleService = Depends(get_role_service),
    current_user: User = Depends(get_current_user),
):
    role = service.assign_permissions(role_id, data)
    return success(data=role.permissions, message="角色权限已分配")