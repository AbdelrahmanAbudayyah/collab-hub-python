import os
import pathlib
from typing import AsyncGenerator

import pytest
import pytest_asyncio

# Must set env vars BEFORE any app module is imported
os.environ.setdefault("DB_URL", "mysql+pymysql://test:test@localhost/testdb")
os.environ.setdefault("JWT_SECRET", "test-jwt-secret-key-for-testing-purposes-only!")
os.environ.setdefault("UPLOAD_DIR", "/tmp/collabhub_test_uploads")

pathlib.Path("/tmp/collabhub_test_uploads").mkdir(parents=True, exist_ok=True)

from httpx import AsyncClient, ASGITransport  # noqa: E402
from sqlalchemy import text  # noqa: E402
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession  # noqa: E402
from sqlalchemy.pool import StaticPool  # noqa: E402
from sqlalchemy.sql.schema import DefaultClause  # noqa: E402

from sqlalchemy import BigInteger, Integer  # noqa: E402

from app.database import Base  # noqa: E402
import app.models  # noqa: E402, F401 — registers all ORM models with Base.metadata

from app.dependencies import get_db  # noqa: E402
from app.limiter import limiter  # noqa: E402
from app.main import app  # noqa: E402
from app.models.skill import Skill, SkillCategory  # noqa: E402

# Disable rate limiting so auth-endpoint tests don't hit "10/minute"
limiter.enabled = False

# SQLite requires INTEGER (not BIGINT) for autoincrement primary keys to work
for _table in Base.metadata.sorted_tables:
    for _col in _table.c:
        if isinstance(_col.type, BigInteger) and _col.primary_key:
            _col.type = Integer()

# SQLite doesn't support "ON UPDATE CURRENT_TIMESTAMP" — patch it out before create_all
for _table in Base.metadata.sorted_tables:
    for _col in _table.c:
        _sd = _col.server_default
        if _sd is not None and hasattr(_sd, "arg") and "ON UPDATE" in str(_sd.arg):
            _col.server_default = DefaultClause(text("CURRENT_TIMESTAMP"))

TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"


@pytest_asyncio.fixture(scope="session")
async def engine():
    e = create_async_engine(
        TEST_DATABASE_URL,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    async with e.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield e
    await e.dispose()


@pytest_asyncio.fixture
async def db_session(engine) -> AsyncGenerator[AsyncSession, None]:
    factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with factory() as session:
        yield session
    # Wipe all data after each test (reverse FK order)
    async with engine.begin() as conn:
        for table in reversed(Base.metadata.sorted_tables):
            await conn.execute(table.delete())


@pytest_asyncio.fixture
async def client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    async def _override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = _override_get_db
    async with AsyncClient(transport=ASGITransport(app=app), base_url="https://test") as ac:
        yield ac
    app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def seeded_skills(db_session: AsyncSession) -> list[Skill]:
    skills = [
        Skill(name="Python", category=SkillCategory.LANGUAGE),
        Skill(name="React", category=SkillCategory.FRAMEWORK),
        Skill(name="Docker", category=SkillCategory.TOOL),
    ]
    db_session.add_all(skills)
    await db_session.commit()
    for s in skills:
        await db_session.refresh(s)
    return skills


# ---------- helpers (plain async functions, not fixtures) ----------

async def register_and_login(
    client: AsyncClient,
    email: str = "user@example.com",
    password: str = "Password123",
    first_name: str = "Alice",
    last_name: str = "Smith",
) -> tuple[str, dict]:
    resp = await client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "password": password,
            "first_name": first_name,
            "last_name": last_name,
        },
    )
    assert resp.status_code == 201, resp.text
    data = resp.json()["data"]
    return data["accessToken"], data["user"]


def auth_headers(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}