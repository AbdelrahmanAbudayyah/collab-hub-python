from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_current_user, get_db
from app.models.user import User
from app.schemas.common import ApiResponse
from app.schemas.join_request import (
    JoinRequestRequest,
    JoinRequestResponse,
    MembershipStatusResponse,
    ReviewJoinRequest,
)
from app.services import join_request_service

router = APIRouter(tags=["Join Requests"])


@router.post("/projects/{project_id}/join-requests", response_model=ApiResponse[JoinRequestResponse], status_code=201)
async def send_join_request(
    project_id: int,
    data: JoinRequestRequest,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
):
    return ApiResponse.ok(
        await join_request_service.send_join_request(session, project_id, current_user.id, data.message)
    )


@router.get("/projects/{project_id}/join-requests", response_model=ApiResponse[list[JoinRequestResponse]])
async def get_project_requests(
    project_id: int,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
):
    return ApiResponse.ok(
        await join_request_service.get_project_requests(session, project_id, current_user.id)
    )


@router.get("/projects/{project_id}/membership-status", response_model=ApiResponse[MembershipStatusResponse])
async def membership_status(
    project_id: int,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
):
    return ApiResponse.ok(
        await join_request_service.get_membership_status(session, project_id, current_user.id)
    )


@router.post("/projects/{project_id}/interest", response_model=ApiResponse[dict])
async def toggle_interest(
    project_id: int,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
):
    interested = await join_request_service.toggle_interest(session, project_id, current_user.id)
    return ApiResponse.ok({"interested": interested})


@router.delete("/projects/{project_id}/interest", response_model=ApiResponse)
async def remove_interest(
    project_id: int,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
):
    await join_request_service.remove_interest(session, project_id, current_user.id)
    return ApiResponse.ok(None)


@router.put("/projects/{project_id}/join-requests/{request_id}", response_model=ApiResponse[JoinRequestResponse])
async def review_join_request(
    project_id: int,
    request_id: int,
    data: ReviewJoinRequest,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
):
    return ApiResponse.ok(
        await join_request_service.review_join_request(session, request_id, current_user.id, data)
    )


@router.delete("/join-requests/{request_id}", response_model=ApiResponse)
async def cancel_join_request(
    request_id: int,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
):
    await join_request_service.cancel_join_request(session, request_id, current_user.id)
    return ApiResponse.ok(None)