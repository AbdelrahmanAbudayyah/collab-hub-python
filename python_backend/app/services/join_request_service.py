from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.exceptions import BadRequestException, ForbiddenException, NotFoundException
from app.models.join_request import JoinRequest, JoinRequestStatus, ProjectInterest
from app.models.notification import NotificationType
from app.models.project import Project, ProjectMember
from app.schemas.join_request import (
    JoinRequestResponse,
    MembershipStatusResponse,
    ReviewJoinRequest,
)
from app.services.notification_service import create_notification


async def send_join_request(
    session: AsyncSession, project_id: int, user_id: int, message: str | None
) -> JoinRequestResponse:
    from app.models.project import Project
    project = await session.get(Project, project_id)
    if not project:
        raise NotFoundException("Project not found")
    if project.owner_id == user_id:
        raise BadRequestException("You cannot join your own project")

    member_count = (await session.execute(
        select(func.count()).select_from(ProjectMember).where(ProjectMember.project_id == project_id)
    )).scalar_one()
    if member_count >= project.max_team_size:
        raise BadRequestException("This project's team is already full")

    existing_member = (await session.execute(
        select(ProjectMember).where(
            ProjectMember.project_id == project_id,
            ProjectMember.user_id == user_id,
        )
    )).scalar_one_or_none()
    if existing_member:
        raise BadRequestException("You are already a member of this project")

    existing = (await session.execute(
        select(JoinRequest).where(
            JoinRequest.project_id == project_id,
            JoinRequest.user_id == user_id,
            JoinRequest.status == JoinRequestStatus.PENDING,
        )
    )).scalar_one_or_none()
    if existing:
        raise BadRequestException("You already have a pending request for this project")

    jr = JoinRequest(project_id=project_id, user_id=user_id, message=message)
    session.add(jr)
    await session.flush()
    await create_notification(
        session,
        recipient_id=project.owner_id,
        type=NotificationType.JOIN_REQUEST_RECEIVED,
        title=f'New join request for "{project.title}"',
        reference_id=jr.id,
        reference_type="JOIN_REQUEST",
    )
    await session.commit()
    await session.refresh(jr)
    return JoinRequestResponse.from_join_request(jr)


async def get_project_requests(
    session: AsyncSession, project_id: int, requester_id: int
) -> list[JoinRequestResponse]:
    project = await session.get(Project, project_id)
    if not project:
        raise NotFoundException("Project not found")
    if project.owner_id != requester_id:
        raise ForbiddenException("Only the owner can view join requests")

    rows = (await session.execute(
        select(JoinRequest)
        .where(JoinRequest.project_id == project_id)
        .order_by(JoinRequest.created_at.desc())
    )).scalars().all()
    return [JoinRequestResponse.from_join_request(jr) for jr in rows]


async def review_join_request(
    session: AsyncSession, request_id: int, requester_id: int, data: ReviewJoinRequest
) -> JoinRequestResponse:
    jr = await session.get(JoinRequest, request_id)
    if not jr:
        raise NotFoundException("Join request not found")
    if jr.project.owner_id != requester_id:
        raise ForbiddenException("Only the owner can review join requests")
    if jr.status != JoinRequestStatus.PENDING:
        raise BadRequestException("Request has already been reviewed")
    if data.status not in (JoinRequestStatus.APPROVED, JoinRequestStatus.REJECTED):
        raise BadRequestException("Status must be APPROVED or REJECTED")

    jr.status = data.status
    jr.reviewed_at = datetime.now(timezone.utc)

    if data.status == JoinRequestStatus.APPROVED:
        session.add(ProjectMember(project_id=jr.project_id, user_id=jr.user_id))
        await create_notification(
            session,
            recipient_id=jr.user_id,
            type=NotificationType.JOIN_REQUEST_APPROVED,
            title=f'Your request to join "{jr.project.title}" was approved',
            reference_id=jr.project_id,
            reference_type="PROJECT",
        )
    else:
        await create_notification(
            session,
            recipient_id=jr.user_id,
            type=NotificationType.JOIN_REQUEST_REJECTED,
            title=f'Your request to join "{jr.project.title}" was not accepted',
            reference_id=jr.project_id,
            reference_type="PROJECT",
        )

    await session.commit()
    await session.refresh(jr)
    return JoinRequestResponse.from_join_request(jr)


async def cancel_join_request(
    session: AsyncSession, request_id: int, user_id: int
) -> None:
    jr = await session.get(JoinRequest, request_id)
    if not jr:
        raise NotFoundException("Join request not found")
    if jr.user_id != user_id:
        raise ForbiddenException("Cannot cancel another user's request")
    if jr.status != JoinRequestStatus.PENDING:
        raise BadRequestException("Only pending requests can be cancelled")
    jr.status = JoinRequestStatus.CANCELLED
    await session.commit()


async def toggle_interest(
    session: AsyncSession, project_id: int, user_id: int
) -> bool:
    existing = (await session.execute(
        select(ProjectInterest).where(
            ProjectInterest.project_id == project_id,
            ProjectInterest.user_id == user_id,
        )
    )).scalar_one_or_none()

    if existing:
        await session.delete(existing)
        await session.commit()
        return False
    else:
        session.add(ProjectInterest(project_id=project_id, user_id=user_id))
        await session.commit()
        return True


async def remove_interest(
    session: AsyncSession, project_id: int, user_id: int
) -> None:
    existing = (await session.execute(
        select(ProjectInterest).where(
            ProjectInterest.project_id == project_id,
            ProjectInterest.user_id == user_id,
        )
    )).scalar_one_or_none()
    if existing:
        await session.delete(existing)
        await session.commit()


async def get_membership_status(
    session: AsyncSession, project_id: int, user_id: int
) -> MembershipStatusResponse:
    member = (await session.execute(
        select(ProjectMember).where(
            ProjectMember.project_id == project_id,
            ProjectMember.user_id == user_id,
        )
    )).scalar_one_or_none()

    if member:
        return MembershipStatusResponse(status="MEMBER", interested=False)

    pending = (await session.execute(
        select(JoinRequest).where(
            JoinRequest.project_id == project_id,
            JoinRequest.user_id == user_id,
            JoinRequest.status == JoinRequestStatus.PENDING,
        )
    )).scalar_one_or_none()

    interested = (await session.execute(
        select(ProjectInterest).where(
            ProjectInterest.project_id == project_id,
            ProjectInterest.user_id == user_id,
        )
    )).scalar_one_or_none()

    return MembershipStatusResponse(
        status="PENDING" if pending else "NONE",
        interested=interested is not None,
    )