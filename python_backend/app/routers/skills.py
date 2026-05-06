from collections import defaultdict

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_db
from app.models.skill import Skill
from app.schemas.common import ApiResponse
from app.schemas.skill import SkillResponse

router = APIRouter(prefix="/skills", tags=["Skills"])


@router.get("", response_model=ApiResponse[dict])
async def list_skills(session: AsyncSession = Depends(get_db)):
    skills = (await session.execute(select(Skill).order_by(Skill.name))).scalars().all()
    grouped: dict[str, list] = defaultdict(list)
    for s in skills:
        grouped[s.category.value].append(SkillResponse.model_validate(s).model_dump())
    return ApiResponse.ok(dict(grouped))