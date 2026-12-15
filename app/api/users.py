from typing import Any, Dict, Optional
from uuid import UUID
from fastapi import APIRouter, Depends, Query

from app.core.dependencies import require_admin, require_authenticated_user
from app.models.admin import Admin
from app.schemas.common import PaginatedResponse, ResponseEnvelope
from app.schemas.user import AdminUserUpdate, UserDetailResponse, UserResponse, UserUpdate
from app.services.user_service import user_service

router = APIRouter(prefix="/users", tags=["Users"])
admin_router = APIRouter(prefix="/admin/users", tags=["Admin Users"])


@router.get(
    "/me",
    response_model=ResponseEnvelope[UserResponse],
    summary="Get authenticated user profile"
)
async def get_current_user_profile(
    current_user: Dict[str, Any] = Depends(require_authenticated_user)
) -> ResponseEnvelope[UserResponse]:
    profile = await user_service.get_profile(current_user["id"])
    return ResponseEnvelope(
        success=True,
        message="User profile retrieved successfully",
        data=profile
    )


@router.put(
    "/me",
    response_model=ResponseEnvelope[UserResponse],
    summary="Update authenticated user profile"
)
async def update_current_user_profile(
    user_update: UserUpdate,
    current_user: Dict[str, Any] = Depends(require_authenticated_user)
) -> ResponseEnvelope[UserResponse]:
    updated_profile = await user_service.update_profile(current_user["id"], user_update)
    return ResponseEnvelope(
        success=True,
        message="Profile updated successfully",
        data=updated_profile
    )


# =============================================================================
# ADMIN USER MANAGEMENT ENDPOINTS
# =============================================================================

@admin_router.get(
    "",
    response_model=PaginatedResponse[UserResponse],
    summary="List all users with filters and pagination (Admin only)"
)
async def list_admin_users(
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(20, ge=1, le=100, description="Items per page"),
    search: Optional[str] = Query(None, description="Search by name, email, or mobile number"),
    is_active: Optional[bool] = Query(None, description="Filter by active status"),
    country_code: Optional[str] = Query(None, description="Filter by country code"),
    current_admin: Admin = Depends(require_admin),
) -> PaginatedResponse[UserResponse]:
    return await user_service.list_users(
        page=page,
        limit=limit,
        search=search,
        is_active=is_active,
        country_code=country_code,
    )


@admin_router.get(
    "/{user_id}",
    response_model=ResponseEnvelope[UserDetailResponse],
    summary="Get single user details with addresses and all orders (Admin only)"
)
async def get_admin_user_details(
    user_id: UUID,
    current_admin: Admin = Depends(require_admin),
) -> ResponseEnvelope[UserDetailResponse]:
    user_details = await user_service.get_user_details(user_id)
    return ResponseEnvelope(
        success=True,
        message="User details retrieved successfully",
        data=user_details,
    )


@admin_router.put(
    "/{user_id}",
    response_model=ResponseEnvelope[UserResponse],
    summary="Update user details (Admin only)"
)
async def update_admin_user(
    user_id: UUID,
    user_in: AdminUserUpdate,
    current_admin: Admin = Depends(require_admin),
) -> ResponseEnvelope[UserResponse]:
    updated_user = await user_service.update_user(user_id, user_in)
    return ResponseEnvelope(
        success=True,
        message="User updated successfully",
        data=updated_user,
    )


@admin_router.delete(
    "/{user_id}",
    response_model=ResponseEnvelope[None],
    summary="Soft-delete/deactivate user (Admin only)"
)
async def delete_admin_user(
    user_id: UUID,
    current_admin: Admin = Depends(require_admin),
) -> ResponseEnvelope[None]:
    await user_service.delete_user(user_id)
    return ResponseEnvelope(
        success=True,
        message="User deleted successfully",
    )
