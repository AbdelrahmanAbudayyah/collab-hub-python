from fastapi import UploadFile
from sqlalchemy import delete, insert, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.exceptions import NotFoundException
from app.models.skill import Skill
from app.models.user import User, user_skill
from app.schemas.user import UpdateProfileRequest, UpdateSkillsRequest, UserResponse
from app.services.file_storage_service import save_file


async def _load_user(session: AsyncSession, user_id: int) -> User:
    result = await session.execute(
        select(User)
        .options(selectinload(User.skills))
        .where(User.id == user_id)
        .execution_options(populate_existing=True)
    )
    user = result.scalar_one_or_none()
    if not user:
        raise NotFoundException("User not found")
    return user


async def get_user(session: AsyncSession, user_id: int) -> UserResponse:
    return UserResponse.model_validate(await _load_user(session, user_id))


async def update_profile(
    session: AsyncSession, user: User, data: UpdateProfileRequest
) -> UserResponse:
    for field, value in data.model_dump(exclude_none=True).items():
        setattr(user, field, value)
    await session.commit()
    return UserResponse.model_validate(await _load_user(session, user.id))


async def update_profile_picture(
    session: AsyncSession, user: User, file: UploadFile
) -> UserResponse:
    filename = await save_file(file)
    user.profile_pic_url = f"/uploads/{filename}"
    await session.commit()
    return UserResponse.model_validate(await _load_user(session, user.id))


async def update_skills(
    session: AsyncSession, user: User, data: UpdateSkillsRequest
) -> UserResponse:
    # Manipulate the association table directly to avoid ORM collection init issues
    await session.execute(delete(user_skill).where(user_skill.c.user_id == user.id))
    if data.skill_ids:
        await session.execute(
            insert(user_skill).values(
                [{"user_id": user.id, "skill_id": sid} for sid in data.skill_ids]
            )
        )
    await session.commit()
    return UserResponse.model_validate(await _load_user(session, user.id))