from math import ceil

from sqlalchemy import delete, func, insert, or_, select as sa_select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.exceptions import ForbiddenException, NotFoundException
from app.models.join_request import ProjectInterest
from app.models.notification import NotificationType
from app.models.project import Project, ProjectMember, ProjectStatus, ProjectTask, ProjectVisibility, project_skill
from app.models.skill import Skill
from app.schemas.project import (
    CreateProjectRequest,
    ProjectMemberResponse,
    ProjectResponse,
    UpdateProjectRequest,
)
from app.services.notification_service import create_notification


async def _load_project(session: AsyncSession, project_id: int) -> Project:
    result = await session.execute(
        sa_select(Project)
        .options(
            selectinload(Project.skills),
            selectinload(Project.tasks),
            selectinload(Project.members).selectinload(ProjectMember.user),
            selectinload(Project.owner),
        )
        .where(Project.id == project_id)
        .execution_options(populate_existing=True)
    )
    project = result.scalar_one_or_none()
    if not project:
        raise NotFoundException("Project not found")
    return project


async def create_project(
    session: AsyncSession, owner_id: int, data: CreateProjectRequest
) -> ProjectResponse:
    project = Project(
        owner_id=owner_id,
        title=data.title,
        description=data.description,
        max_team_size=data.max_team_size,
        github_url=data.github_url,
        custom_skills=data.custom_skills or [],
    )
    session.add(project)
    await session.flush()

    if data.skill_ids:
        await session.execute(
            insert(project_skill).values(
                [{"project_id": project.id, "skill_id": sid} for sid in data.skill_ids]
            )
        )

    for task_data in data.tasks:
        session.add(ProjectTask(
            project_id=project.id,
            title=task_data.title,
            description=task_data.description,
        ))

    session.add(ProjectMember(project_id=project.id, user_id=owner_id, role="Owner"))
    await session.commit()
    return ProjectResponse.from_project(await _load_project(session, project.id))


async def get_project(session: AsyncSession, project_id: int) -> ProjectResponse:
    return ProjectResponse.from_project(await _load_project(session, project_id))


async def get_members(session: AsyncSession, project_id: int) -> list[ProjectMemberResponse]:
    project = await _load_project(session, project_id)
    return [ProjectMemberResponse.from_member(m) for m in project.members]


async def get_my_owned(session: AsyncSession, user_id: int) -> list[ProjectResponse]:
    rows = (
        await session.execute(
            sa_select(Project)
            .options(
                selectinload(Project.skills),
                selectinload(Project.tasks),
                selectinload(Project.members).selectinload(ProjectMember.user),
                selectinload(Project.owner),
            )
            .where(Project.owner_id == user_id)
            .order_by(Project.created_at.desc())
        )
    ).scalars().all()
    return [ProjectResponse.from_project(p) for p in rows]


async def get_my_joined(session: AsyncSession, user_id: int) -> list[ProjectResponse]:
    rows = (
        await session.execute(
            sa_select(Project)
            .options(
                selectinload(Project.skills),
                selectinload(Project.tasks),
                selectinload(Project.members).selectinload(ProjectMember.user),
                selectinload(Project.owner),
            )
            .join(ProjectMember, ProjectMember.project_id == Project.id)
            .where(
                ProjectMember.user_id == user_id,
                Project.owner_id != user_id,
            )
            .order_by(Project.created_at.desc())
        )
    ).scalars().all()
    return [ProjectResponse.from_project(p) for p in rows]


async def get_my_interested(session: AsyncSession, user_id: int) -> list[ProjectResponse]:
    rows = (
        await session.execute(
            sa_select(Project)
            .options(
                selectinload(Project.skills),
                selectinload(Project.tasks),
                selectinload(Project.members).selectinload(ProjectMember.user),
                selectinload(Project.owner),
            )
            .join(ProjectInterest, ProjectInterest.project_id == Project.id)
            .where(ProjectInterest.user_id == user_id)
            .order_by(Project.created_at.desc())
        )
    ).scalars().all()
    return [ProjectResponse.from_project(p) for p in rows]


async def list_projects(
    session: AsyncSession,
    page: int,
    size: int,
    q: str | None,
    skill_ids: list[int] | None,
    status: ProjectStatus | None = None,
    school: str | None = None,
) -> tuple[list[ProjectResponse], int]:
    stmt = (
        sa_select(Project)
        .where(Project.visibility == ProjectVisibility.PUBLIC)
        .order_by(Project.created_at.desc())
    )
    if q:
        stmt = stmt.where(
            or_(
                Project.title.ilike(f"%{q}%"),
                Project.description.ilike(f"%{q}%"),
            )
        )
    if skill_ids:
        for sid in skill_ids:
            stmt = stmt.where(Project.skills.any(Skill.id == sid))
    if status:
        stmt = stmt.where(Project.status == status)
    if school:
        from app.models.user import User
        stmt = stmt.join(User, User.id == Project.owner_id).where(
            User.school_name.ilike(f"%{school}%")
        )

    count = (
        await session.execute(sa_select(func.count()).select_from(stmt.subquery()))
    ).scalar_one()

    rows = (
        await session.execute(
            stmt
            .options(
                selectinload(Project.skills),
                selectinload(Project.tasks),
                selectinload(Project.members).selectinload(ProjectMember.user),
                selectinload(Project.owner),
            )
            .offset((page - 1) * size)
            .limit(size)
        )
    ).scalars().all()

    return [ProjectResponse.from_project(p) for p in rows], count


async def update_project(
    session: AsyncSession, project_id: int, user_id: int, data: UpdateProjectRequest
) -> ProjectResponse:
    project = await _load_project(session, project_id)
    if project.owner_id != user_id:
        raise ForbiddenException("Only the owner can update this project")

    for field, value in data.model_dump(exclude_none=True, exclude={"skill_ids"}).items():
        setattr(project, field, value)

    if data.skill_ids is not None:
        await session.execute(delete(project_skill).where(project_skill.c.project_id == project_id))
        if data.skill_ids:
            await session.execute(
                insert(project_skill).values(
                    [{"project_id": project_id, "skill_id": sid} for sid in data.skill_ids]
                )
            )

    await session.commit()

    refreshed = await _load_project(session, project_id)
    for member in refreshed.members:
        if member.user_id != user_id:
            await create_notification(
                session,
                recipient_id=member.user_id,
                type=NotificationType.PROJECT_UPDATED,
                title=f'"{refreshed.title}" was updated',
                reference_id=refreshed.id,
                reference_type="PROJECT",
            )
    await session.commit()

    return ProjectResponse.from_project(await _load_project(session, project_id))


async def delete_project(
    session: AsyncSession, project_id: int, user_id: int
) -> None:
    project = await _load_project(session, project_id)
    if project.owner_id != user_id:
        raise ForbiddenException("Only the owner can delete this project")
    await session.delete(project)
    await session.commit()


async def remove_member(
    session: AsyncSession, project_id: int, member_user_id: int, requester_id: int
) -> ProjectResponse:
    project = await _load_project(session, project_id)
    if project.owner_id != requester_id:
        raise ForbiddenException("Only the owner can remove members")
    if member_user_id == requester_id:
        raise ForbiddenException("Owner cannot remove themselves")

    member = next((m for m in project.members if m.user_id == member_user_id), None)
    if not member:
        raise NotFoundException("Member not found")

    await session.delete(member)
    await create_notification(
        session,
        recipient_id=member_user_id,
        type=NotificationType.MEMBER_REMOVED,
        title=f'You were removed from "{project.title}"',
        reference_id=project.id,
        reference_type="PROJECT",
    )
    await session.commit()
    return ProjectResponse.from_project(await _load_project(session, project_id))


async def leave_project(
    session: AsyncSession, project_id: int, user_id: int
) -> None:
    project = await _load_project(session, project_id)
    if project.owner_id == user_id:
        raise ForbiddenException("Owner cannot leave — delete the project instead")

    member = next((m for m in project.members if m.user_id == user_id), None)
    if not member:
        raise NotFoundException("You are not a member of this project")

    await session.delete(member)
    await create_notification(
        session,
        recipient_id=project.owner_id,
        type=NotificationType.MEMBER_LEFT,
        title=f'A member left your project "{project.title}"',
        reference_id=project.id,
        reference_type="PROJECT",
    )
    await session.commit()