from fastapi import APIRouter, Depends, Query

from app.schemas.response import ApiResponse, success, error
from app.schemas.permission import PermissionResponse, PermissionCreate, PermissionUpdate
from app.services.permission_service import PermissionService
from app.api.deps import get_pagination_params, get_permission_service, get_current_user
from app.models.user import User
from app.schemas.pagination import PageResponse, PaginationParams

router = APIRouter(
    prefix="/permissions",
)

@router.post("", response_model=ApiResponse[PermissionResponse])
def permission_create_api(
    data: PermissionCreate,
    service: PermissionService = Depends(get_permission_service),
    current_user: User = Depends(get_current_user),
):
    permission = service.create_permission(data)
    return success(data=permission)

@router.get("", response_model=ApiResponse[PageResponse[PermissionResponse]])
def get_permission_list_api(
    pagination: PaginationParams = Depends(get_pagination_params),
    keyword: str | None = Query(default=None),
    service: PermissionService = Depends(get_permission_service),
    current_user: User = Depends(get_current_user),
):
    result = service.get_permission_list(pagination, keyword)
    return success(data=result)

@router.get("/{permission_id}", response_model=ApiResponse[PermissionResponse])
def get_permission_detail_api(
    permission_id: int,
    service: PermissionService = Depends(get_permission_service),
    current_user: User = Depends(get_current_user),
):
    permission = service.get_permission_or_404(permission_id)
    return success(data=permission)

@router.patch("/{permission_id}", response_model=ApiResponse[PermissionResponse])
def update_permission_api(
    permission_id: int,
    update_data: PermissionUpdate,
    service: PermissionService = Depends(get_permission_service),
    current_user: User = Depends(get_current_user),
):
    permission = service.update_permission(permission_id, update_data)
    return success(data=permission)

@router.delete("/{permission_id}", response_model=ApiResponse[None])
def delete_permission_api(
    permission_id: int,
    service: PermissionService = Depends(get_permission_service),
    current_user: User = Depends(get_current_user),
):
    service.delete_permission(permission_id)
    return success(message="删除成功")
