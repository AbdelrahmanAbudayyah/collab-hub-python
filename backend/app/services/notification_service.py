from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.notification import Notification, NotificationType
from app.schemas.notification import NotificationResponse


async def create_notification(
    session: AsyncSession,
    recipient_id: int,
    type: NotificationType,
    title: str,
    body: str | None = None,
    reference_id: int | None = None,
    reference_type: str | None = None,
) -> None:
    n = Notification(
        recipient_id=recipient_id,
        type=type,
        title=title,
        body=body,
        reference_id=reference_id,
        reference_type=reference_type,
    )
    session.add(n)


async def get_notifications(
    session: AsyncSession, user_id: int
) -> list[NotificationResponse]:
    rows = (
        await session.execute(
            select(Notification)
            .where(Notification.recipient_id == user_id)
            .order_by(Notification.created_at.desc())
        )
    ).scalars().all()
    return [NotificationResponse.from_notification(n) for n in rows]


async def get_unread_count(session: AsyncSession, user_id: int) -> int:
    return (
        await session.execute(
            select(func.count()).where(
                Notification.recipient_id == user_id,
                Notification.is_read == False,
            )
        )
    ).scalar_one()


async def mark_one_read(session: AsyncSession, notification_id: int, user_id: int) -> None:
    n = await session.get(Notification, notification_id)
    if n and n.recipient_id == user_id:
        n.is_read = True
        await session.commit()


async def mark_all_read(session: AsyncSession, user_id: int) -> None:
    rows = (
        await session.execute(
            select(Notification).where(
                Notification.recipient_id == user_id,
                Notification.is_read == False,
            )
        )
    ).scalars().all()
    for n in rows:
        n.is_read = True
    await session.commit()