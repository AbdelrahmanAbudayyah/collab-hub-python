from datetime import datetime

from pydantic import Field, field_validator

from app.schemas.common import CamelModel
from app.schemas.skill import SkillResponse


class UserResponse(CamelModel):
    id: int
    email: str
    first_name: str
    last_name: str
    bio: str | None = None
    profile_pic_url: str | None = None
    linkedin_url: str | None = None
    github_url: str | None = None
    school_name: str | None = None
    skills: list[SkillResponse] = []
    custom_skills: list[str] = []
    created_at: datetime

    @field_validator("skills", "custom_skills", mode="before")
    @classmethod
    def coerce_none_to_list(cls, v):
        return v if v is not None else []


class UpdateProfileRequest(CamelModel):
    first_name: str | None = Field(None, min_length=1, max_length=100)
    last_name: str | None = Field(None, min_length=1, max_length=100)
    bio: str | None = Field(None, max_length=1000)
    linkedin_url: str | None = Field(None, max_length=500)
    github_url: str | None = Field(None, max_length=500)
    school_name: str | None = Field(None, max_length=200)
    custom_skills: list[str] | None = None


class UpdateSkillsRequest(CamelModel):
    skill_ids: list[int]