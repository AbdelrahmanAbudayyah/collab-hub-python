from math import ceil

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_current_user, get_db
from app.models.project import ProjectStatus
from app.models.user import User
from app.schemas.common import ApiResponse, PagedResponse
from app.schemas.project import (
    CreateProjectRequest,
    ProjectMemberResponse,
    ProjectResponse,
    UpdateProjectRequest,
)
from app.services import project_service

router = APIRouter(prefix="/projects", tags=["Projects"])


@router.post("", response_model=ApiResponse[ProjectResponse], status_code=201)
async def create_project(
    data: CreateProjectRequest,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
):
    return ApiResponse.ok(await project_service.create_project(session, current_user.id, data))


@router.get("/me/owned", response_model=ApiResponse[list[ProjectResponse]])
async def my_owned_projects(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
):
    return ApiResponse.ok(await project_service.get_my_owned(session, current_user.id))


@router.get("/me/joined", response_model=ApiResponse[list[ProjectResponse]])
async def my_joined_projects(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
):
    return ApiResponse.ok(await project_service.get_my_joined(session, current_user.id))


@router.get("/me/interested", response_model=ApiResponse[list[ProjectResponse]])
async def my_interested_projects(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
):
    return ApiResponse.ok(await project_service.get_my_interested(session, current_user.id))


@router.get("", response_model=ApiResponse[PagedResponse[ProjectResponse]])
async def list_projects(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=50),
    q: str | None = Query(None),
    skill_ids: list[int] | None = Query(None),
    status: ProjectStatus | None = Query(None),
    school: str | None = Query(None),
    session: AsyncSession = Depends(get_db),
):
    projects, total = await project_service.list_projects(
        session, page, size, q, skill_ids, status, school
    )
    return ApiResponse.ok(PagedResponse(
        content=projects,
        page=page,
        size=size,
        total_elements=total,
        total_pages=ceil(total / size) if size else 0,
    ))


@router.get("/{project_id}", response_model=ApiResponse[ProjectResponse])
async def get_project(project_id: int, session: AsyncSession = Depends(get_db)):
    return ApiResponse.ok(await project_service.get_project(session, project_id))


@router.get("/{project_id}/members", response_model=ApiResponse[list[ProjectMemberResponse]])
async def get_project_members(project_id: int, session: AsyncSession = Depends(get_db)):
    return ApiResponse.ok(await project_service.get_members(session, project_id))


@router.put("/{project_id}", response_model=ApiResponse[ProjectResponse])
async def update_project(
    project_id: int,
    data: UpdateProjectRequest,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
):
    return ApiResponse.ok(await project_service.update_project(session, project_id, current_user.id, data))


@router.delete("/{project_id}", response_model=ApiResponse)
async def delete_project(
    project_id: int,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
):
    await project_service.delete_project(session, project_id, current_user.id)
    return ApiResponse.ok(None)


@router.delete("/{project_id}/members/me", response_model=ApiResponse)
async def leave_project(
    project_id: int,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
):
    await project_service.leave_project(session, project_id, current_user.id)
    return ApiResponse.ok(None)


@router.delete("/{project_id}/members/{user_id}", response_model=ApiResponse[ProjectResponse])
async def remove_member(
    project_id: int,
    user_id: int,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_db),
):
    return ApiResponse.ok(await project_service.remove_member(session, project_id, user_id, current_user.id))