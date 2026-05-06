from fastapi import APIRouter, Depends, File, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_current_user, get_db
from app.models.user import User
from app.schemas.common import ApiResponse
from app.schemas.user import UpdateProfileRequest, UpdateSkillsRequest, UserResponse
from app.services import user_service

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/me", response_model=ApiResponse[UserResponse])
async def get_me(current_user: User = Depends(get_current_user)):
    return ApiResponse.ok(UserResponse.model_validate(current_user))


@router.get("/{user_id}", response_model=ApiResponse[UserResponse])
async def get_user(user_id: int, session: AsyncSession = Depends(get_db)):
    return ApiResponse.ok(await user_service.get_user(session, user_id))


@router.put("/me", response_model=ApiResponse[UserResponse])
async def update_profile(
    data: UpdateProfileRequest,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
):
    return ApiResponse.ok(await user_service.update_profile(session, current_user, data))


@router.post("/me/profile-pic", response_model=ApiResponse[UserResponse])
async def update_profile_picture(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
):
    return ApiResponse.ok(await user_service.update_profile_picture(session, current_user, file))


@router.put("/me/skills", response_model=ApiResponse[UserResponse])
async def update_skills(
    data: UpdateSkillsRequest,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
):
    return ApiResponse.ok(await user_service.update_skills(session, current_user, data))