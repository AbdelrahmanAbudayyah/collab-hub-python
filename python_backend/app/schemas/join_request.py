from pydantic import Field

from app.models.join_request import JoinRequestStatus
from app.schemas.common import CamelModel


class JoinRequestRequest(CamelModel):
    message: str | None = Field(None, max_length=1000)


class ReviewJoinRequest(CamelModel):
    status: JoinRequestStatus = Field(..., description="APPROVED or REJECTED")


class JoinRequestResponse(CamelModel):
    id: int
    project_id: int
    user_id: int
    user_first_name: str
    user_last_name: str
    user_profile_pic_url: str | None = None
    message: str | None = None
    status: JoinRequestStatus
    reviewed_at: str | None = None
    created_at: str

    @classmethod
    def from_join_request(cls, jr) -> "JoinRequestResponse":
        return cls(
            id=jr.id,
            project_id=jr.project_id,
            user_id=jr.user_id,
            user_first_name=jr.user.first_name,
            user_last_name=jr.user.last_name,
            user_profile_pic_url=jr.user.profile_pic_url,
            message=jr.message,
            status=jr.status,
            reviewed_at=str(jr.reviewed_at) if jr.reviewed_at else None,
            created_at=str(jr.created_at),
        )


class MembershipStatusResponse(CamelModel):
    status: str
    interested: bool