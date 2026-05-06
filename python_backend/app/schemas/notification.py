from app.models.notification import NotificationType
from app.schemas.common import CamelModel


class NotificationResponse(CamelModel):
    id: int
    type: NotificationType
    title: str
    body: str | None = None
    reference_id: int | None = None
    reference_type: str | None = None
    read: bool
    created_at: str

    @classmethod
    def from_notification(cls, n) -> "NotificationResponse":
        return cls(
            id=n.id,
            type=n.type,
            title=n.title,
            body=n.body,
            reference_id=n.reference_id,
            reference_type=n.reference_type,
            read=n.is_read,
            created_at=str(n.created_at),
        )