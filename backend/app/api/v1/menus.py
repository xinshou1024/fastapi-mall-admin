from fastapi import APIRouter, Depends, Query

from app.models.user import User
from app.schemas.response import ApiResponse, success
from app.schemas.pagination import PaginationParams, PageResponse
from app.services.menu_service import MenuService
from app.api.deps import get_current_user, get_menu_service, get_pagination_params
from app.schemas.menu import MenuResponse, MenuCreate, MenuUpdate, MenuTreeResponse

router = APIRouter(
    prefix="/menus",
    tags=["菜单管理"],
)


@router.post("", response_model=ApiResponse[MenuResponse])
def menu_create_api(
    data: MenuCreate,
    service: MenuService = Depends(get_menu_service),
    current_user: User = Depends(get_current_user),
):
    menu = service.create_menu(data)
    return success(data=menu)


@router.get("", response_model=ApiResponse[PageResponse[MenuResponse]])
def get_menu_list_api(
    pagination: PaginationParams = Depends(get_pagination_params),
    keyword: str | None = Query(default=None),
    service: MenuService = Depends(get_menu_service),
    current_user: User = Depends(get_current_user),
):
    result = service.get_menu_list(pagination, keyword)
    return success(data=result)


@router.get("/tree", response_model=ApiResponse[list[MenuTreeResponse]])
def get_menu_tree_api(
    only_enabled: bool = Query(True, description="是否只查询已启用菜单"),
    include_buttons: bool = Query(False, description="是否包含按钮类型"),
    service: MenuService = Depends(get_menu_service),
    current_user: User = Depends(get_current_user),
):
    result = service.get_menu_tree(only_enabled=only_enabled, include_buttons=include_buttons)
    return success(data=result, message="获取菜单树成功")


@router.get("/{menu_id}", response_model=ApiResponse[MenuResponse])
def get_menu_detail_api(
    menu_id: int,
    service: MenuService = Depends(get_menu_service),
    current_user: User = Depends(get_current_user),
):
    menu = service.get_menu_or_404(menu_id)
    return success(data=menu)


@router.patch("/{menu_id}", response_model=ApiResponse[MenuResponse])
def update_menu_api(
    menu_id: int,
    update_data: MenuUpdate,
    service: MenuService = Depends(get_menu_service),
    current_user: User = Depends(get_current_user),
):
    menu = service.update_menu(menu_id, update_data)
    return success(data=menu)


@router.delete("/{menu_id}", response_model=ApiResponse[None])
def delete_menu_api(
    menu_id: int,
    service: MenuService = Depends(get_menu_service),
    current_user: User = Depends(get_current_user),
):
    service.delete_menu(menu_id)
    return success(message="删除成功")
