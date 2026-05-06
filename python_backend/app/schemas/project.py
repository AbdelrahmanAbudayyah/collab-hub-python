from pydantic import Field

from app.models.project import ProjectStatus
from app.schemas.common import CamelModel
from app.schemas.skill import SkillResponse


class TaskRequest(CamelModel):
    title: str = Field(min_length=1, max_length=200)
    description: str | None = Field(None, max_length=1000)


class CreateProjectRequest(CamelModel):
    title: str = Field(min_length=1, max_length=200)
    description: str = Field(min_length=1)
    max_team_size: int = Field(ge=2, le=100)
    github_url: str | None = Field(None, max_length=500)
    skill_ids: list[int] = []
    custom_skills: list[str] = []
    tasks: list[TaskRequest] = []


class UpdateProjectRequest(CamelModel):
    title: str | None = Field(None, min_length=1, max_length=200)
    description: str | None = Field(None, min_length=1)
    max_team_size: int | None = Field(None, ge=2, le=100)
    github_url: str | None = Field(None, max_length=500)
    skill_ids: list[int] | None = None
    custom_skills: list[str] | None = None
    status: ProjectStatus | None = None


class ProjectTaskResponse(CamelModel):
    id: int
    title: str
    description: str | None = None
    is_filled: bool


class ProjectMemberResponse(CamelModel):
    id: int
    user_id: int
    first_name: str
    last_name: str
    profile_pic_url: str | None = None
    role: str | None = None
    joined_at: str

    @classmethod
    def from_member(cls, member) -> "ProjectMemberResponse":
        return cls(
            id=member.id,
            user_id=member.user_id,
            first_name=member.user.first_name,
            last_name=member.user.last_name,
            profile_pic_url=member.user.profile_pic_url,
            role=member.role,
            joined_at=str(member.joined_at),
        )


class ProjectResponse(CamelModel):
    id: int
    owner_id: int
    owner_first_name: str
    owner_last_name: str
    title: str
    description: str
    max_team_size: int
    github_url: str | None = None
    status: ProjectStatus
    visibility: str
    skills: list[SkillResponse] = []
    custom_skills: list[str] = []
    tasks: list[ProjectTaskResponse] = []
    members: list[ProjectMemberResponse] = []
    created_at: str
    updated_at: str

    @classmethod
    def from_project(cls, project) -> "ProjectResponse":
        return cls(
            id=project.id,
            owner_id=project.owner_id,
            owner_first_name=project.owner.first_name,
            owner_last_name=project.owner.last_name,
            title=project.title,
            description=project.description,
            max_team_size=project.max_team_size,
            github_url=project.github_url,
            status=project.status,
            visibility=project.visibility,
            skills=project.skills,
            custom_skills=project.custom_skills or [],
            tasks=project.tasks,
            members=[ProjectMemberResponse.from_member(m) for m in project.members],
            created_at=str(project.created_at),
            updated_at=str(project.updated_at),
        )