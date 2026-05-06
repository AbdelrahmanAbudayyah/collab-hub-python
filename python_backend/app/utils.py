from math import ceil
from typing import TypeVar

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.common import PagedResponse

T = TypeVar("T")


async def paginate(
    session: AsyncSession,
    stmt,
    response_cls,
    page: int,
    size: int,
) -> PagedResponse:
    count_stmt = select(func.count()).select_from(stmt.subquery())
    total = (await session.execute(count_stmt)).scalar_one()

    rows = (await session.execute(stmt.offset((page - 1) * size).limit(size))).scalars().all()

    return PagedResponse(
        content=[response_cls.model_validate(r) for r in rows],
        page=page,
        size=size,
        total_elements=total,
        total_pages=ceil(total / size) if size else 0,
    )