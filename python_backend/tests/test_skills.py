import pytest
from httpx import AsyncClient

from app.models.skill import Skill
from tests.conftest import auth_headers, register_and_login


async def test_get_skills_returns_grouped_by_category(client: AsyncClient, seeded_skills: list[Skill]):
    resp = await client.get("/api/v1/skills")
    assert resp.status_code == 200
    data = resp.json()["data"]
    # Should be a dict with category keys
    assert isinstance(data, dict)
    assert len(data) > 0


async def test_skills_each_category_maps_to_list_with_correct_fields(
    client: AsyncClient, seeded_skills: list[Skill]
):
    resp = await client.get("/api/v1/skills")
    data = resp.json()["data"]
    for category, items in data.items():
        assert isinstance(items, list)
        for item in items:
            assert "id" in item
            assert "name" in item
            assert "category" in item
            assert item["category"] == category