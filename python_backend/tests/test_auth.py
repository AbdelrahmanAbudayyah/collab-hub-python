import pytest
from httpx import AsyncClient
from sqlalchemy import update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.refresh_token import RefreshToken
from tests.conftest import register_and_login

USER = {
    "email": "auth@example.com",
    "password": "Password123",
    "first_name": "Auth",
    "last_name": "User",
}


async def test_register_returns_201_with_token_and_cookie(client: AsyncClient):
    resp = await client.post("/api/v1/auth/register", json=USER)
    assert resp.status_code == 201
    data = resp.json()["data"]
    assert "accessToken" in data
    assert "refresh_token" in resp.cookies


async def test_register_duplicate_email_returns_409(client: AsyncClient):
    await client.post("/api/v1/auth/register", json=USER)
    resp = await client.post("/api/v1/auth/register", json=USER)
    assert resp.status_code == 409


async def test_register_short_password_returns_422(client: AsyncClient):
    resp = await client.post("/api/v1/auth/register", json={**USER, "password": "short"})
    assert resp.status_code == 422


async def test_register_invalid_email_returns_422(client: AsyncClient):
    resp = await client.post("/api/v1/auth/register", json={**USER, "email": "notanemail"})
    assert resp.status_code == 422


async def test_login_valid_credentials_returns_200(client: AsyncClient):
    await client.post("/api/v1/auth/register", json=USER)
    resp = await client.post(
        "/api/v1/auth/login",
        json={"email": USER["email"], "password": USER["password"]},
    )
    assert resp.status_code == 200
    assert "accessToken" in resp.json()["data"]


async def test_login_wrong_password_returns_401(client: AsyncClient):
    await client.post("/api/v1/auth/register", json=USER)
    resp = await client.post(
        "/api/v1/auth/login",
        json={"email": USER["email"], "password": "WrongPassword"},
    )
    assert resp.status_code == 401


async def test_login_unknown_email_returns_401(client: AsyncClient):
    resp = await client.post(
        "/api/v1/auth/login",
        json={"email": "nobody@example.com", "password": "Password123"},
    )
    assert resp.status_code == 401


async def test_refresh_valid_cookie_returns_new_access_token(client: AsyncClient):
    await client.post("/api/v1/auth/register", json=USER)
    resp = await client.post("/api/v1/auth/refresh")
    assert resp.status_code == 200
    assert "accessToken" in resp.json()["data"]
    # Cookie should be rotated (new value set)
    assert "refresh_token" in resp.cookies


async def test_refresh_missing_cookie_returns_401(client: AsyncClient):
    resp = await client.post("/api/v1/auth/refresh")
    assert resp.status_code == 401


async def test_refresh_revoked_token_returns_401(client: AsyncClient, db_session: AsyncSession):
    await client.post("/api/v1/auth/register", json=USER)
    # Revoke all refresh tokens in DB directly
    await db_session.execute(update(RefreshToken).values(revoked=True))
    await db_session.commit()
    resp = await client.post("/api/v1/auth/refresh")
    assert resp.status_code == 401


async def test_logout_clears_cookie_and_revokes_token(client: AsyncClient):
    await client.post("/api/v1/auth/register", json=USER)
    resp = await client.post("/api/v1/auth/logout")
    assert resp.status_code == 200
    # Subsequent refresh with the now-revoked / cleared cookie should fail
    resp2 = await client.post("/api/v1/auth/refresh")
    assert resp2.status_code == 401


async def test_logout_no_cookie_is_noop(client: AsyncClient):
    resp = await client.post("/api/v1/auth/logout")
    assert resp.status_code == 200