import io

import pytest
from httpx import AsyncClient

from app.models.skill import Skill
from tests.conftest import auth_headers, register_and_login

_TINY_PNG = (
    b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01"
    b"\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\x0cIDATx\x9cc\xf8\x0f\x00"
    b"\x00\x01\x01\x00\x05\x18\xd8N\x00\x00\x00\x00IEND\xaeB`\x82"
)


async def test_get_me_returns_current_user(client: AsyncClient):
    token, user = await register_and_login(client)
    resp = await client.get("/api/v1/users/me", headers=auth_headers(token))
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["email"] == user["email"]
    assert data["firstName"] == user["firstName"]


async def test_get_me_without_token_returns_401(client: AsyncClient):
    resp = await client.get("/api/v1/users/me")
    assert resp.status_code == 401


async def test_get_user_by_id_returns_user(client: AsyncClient):
    token, user = await register_and_login(client)
    resp = await client.get(f"/api/v1/users/{user['id']}", headers=auth_headers(token))
    assert resp.status_code == 200
    assert resp.json()["data"]["id"] == user["id"]


async def test_get_user_unknown_id_returns_404(client: AsyncClient):
    token, _ = await register_and_login(client)
    resp = await client.get("/api/v1/users/99999", headers=auth_headers(token))
    assert resp.status_code == 404


async def test_update_profile_updates_allowed_fields(client: AsyncClient):
    token, _ = await register_and_login(client)
    resp = await client.put(
        "/api/v1/users/me",
        headers=auth_headers(token),
        json={"bio": "Hello world", "github_url": "https://github.com/alice"},
    )
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["bio"] == "Hello world"
    assert data["githubUrl"] == "https://github.com/alice"


async def test_update_profile_no_token_returns_401(client: AsyncClient):
    resp = await client.put("/api/v1/users/me", json={"bio": "Test"})
    assert resp.status_code == 401


async def test_update_skills_replaces_skill_list(client: AsyncClient, seeded_skills: list[Skill]):
    token, _ = await register_and_login(client)
    skill_id = seeded_skills[0].id
    resp = await client.put(
        "/api/v1/users/me/skills",
        headers=auth_headers(token),
        json={"skill_ids": [skill_id]},
    )
    assert resp.status_code == 200
    skill_ids_returned = [s["id"] for s in resp.json()["data"]["skills"]]
    assert skill_id in skill_ids_returned


async def test_upload_profile_pic_valid_image_saves_and_returns_url(client: AsyncClient):
    token, _ = await register_and_login(client)
    resp = await client.post(
        "/api/v1/users/me/profile-pic",
        headers=auth_headers(token),
        files={"file": ("avatar.png", io.BytesIO(_TINY_PNG), "image/png")},
    )
    assert resp.status_code == 200
    assert resp.json()["data"]["profilePicUrl"] is not None


async def test_upload_profile_pic_oversized_returns_400(client: AsyncClient):
    token, _ = await register_and_login(client)
    # 3 MB of zeros — exceeds the 2 MB limit
    big_data = b"\x00" * (3 * 1024 * 1024)
    resp = await client.post(
        "/api/v1/users/me/profile-pic",
        headers=auth_headers(token),
        files={"file": ("big.png", io.BytesIO(big_data), "image/png")},
    )
    assert resp.status_code == 400


async def test_upload_profile_pic_invalid_mime_returns_400(client: AsyncClient):
    token, _ = await register_and_login(client)
    resp = await client.post(
        "/api/v1/users/me/profile-pic",
        headers=auth_headers(token),
        files={"file": ("doc.pdf", io.BytesIO(b"%PDF-1.4"), "application/pdf")},
    )
    assert resp.status_code == 400
