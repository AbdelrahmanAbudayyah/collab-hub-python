from app.models.skill import SkillCategory
from app.schemas.common import CamelModel


class SkillResponse(CamelModel):
    id: int
    name: str
    category: SkillCategory