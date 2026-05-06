import pytest
from httpx import AsyncClient

from tests.conftest import auth_headers, register_and_login

_PROJECT_BODY = {
    "title": "Notif Test Project",
    "description": "Project used to generate notifications",
    "max_team_size": 4,
}


async def _generate_notification(client: AsyncClient) -> tuple[str, str]:
    """
    Register owner + member, create project, send join request.
    Returns (owner_token, member_token) — owner has a JOIN_REQUEST_RECEIVED notification.
    """
    owner_token, _ = await register_and_login(client, email="notif_owner@test.com")
    member_token, _ = await register_and_login(client, email="notif_member@test.com")
    resp = await client.post("/api/v1/projects", headers=auth_headers(owner_token), json=_PROJECT_BODY)
    project = resp.json()["data"]
    await client.post(
        f"/api/v1/projects/{project['id']}/join-requests",
        headers=auth_headers(member_token),
        json={"message": "Hi"},
    )
    return owner_token, member_token


async def test_get_notifications_returns_list(client: AsyncClient):
    owner_token, _ = await _generate_notification(client)
    resp = await client.get("/api/v1/notifications", headers=auth_headers(owner_token))
    assert resp.status_code == 200
    assert isinstance(resp.json()["data"], list)
    assert len(resp.json()["data"]) >= 1


async def test_get_unread_count_returns_correct_count(client: AsyncClient):
    owner_token, _ = await _generate_notification(client)
    resp = await client.get("/api/v1/notifications/unread-count", headers=auth_headers(owner_token))
    assert resp.status_code == 200
    assert resp.json()["data"]["count"] >= 1


async def test_mark_one_notification_as_read(client: AsyncClient):
    owner_token, _ = await _generate_notification(client)
    notifs = await client.get("/api/v1/notifications", headers=auth_headers(owner_token))
    notif_id = notifs.json()["data"][0]["id"]

    resp = await client.put(
        f"/api/v1/notifications/{notif_id}/read",
        headers=auth_headers(owner_token),
    )
    assert resp.status_code == 200

    count_resp = await client.get(
        "/api/v1/notifications/unread-count",
        headers=auth_headers(owner_token),
    )
    assert count_resp.json()["data"]["count"] == 0


async def test_mark_all_notifications_as_read(client: AsyncClient):
    owner_token, _ = await _generate_notification(client)

    resp = await client.put("/api/v1/notifications/read-all", headers=auth_headers(owner_token))
    assert resp.status_code == 200

    count_resp = await client.get(
        "/api/v1/notifications/unread-count",
        headers=auth_headers(owner_token),
    )
    assert count_resp.json()["data"]["count"] == 0


async def test_mark_another_users_notification_is_ignored(client: AsyncClient):
    owner_token, member_token = await _generate_notification(client)

    # Get owner's notification id
    notifs = await client.get("/api/v1/notifications", headers=auth_headers(owner_token))
    notif_id = notifs.json()["data"][0]["id"]

    # Member tries to mark owner's notification — should return 200 (silently ignored)
    resp = await client.put(
        f"/api/v1/notifications/{notif_id}/read",
        headers=auth_headers(member_token),
    )
    assert resp.status_code == 200

    # Owner's notification should still be unread
    count_resp = await client.get(
        "/api/v1/notifications/unread-count",
        headers=auth_headers(owner_token),
    )
    assert count_resp.json()["data"]["count"] >= 1