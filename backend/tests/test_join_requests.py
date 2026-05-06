import pytest
from httpx import AsyncClient

from tests.conftest import auth_headers, register_and_login

_PROJECT_BODY = {
    "title": "Join-Test Project",
    "description": "A project for join-request tests",
    "max_team_size": 5,
}


async def _setup_owner_and_project(client: AsyncClient, suffix: str = "") -> tuple[str, dict, dict]:
    """Register an owner, create a project, return (token, user, project)."""
    token, user = await register_and_login(client, email=f"owner{suffix}@jr.com")
    resp = await client.post("/api/v1/projects", headers=auth_headers(token), json=_PROJECT_BODY)
    project = resp.json()["data"]
    return token, user, project


async def _send_request(client: AsyncClient, token: str, project_id: int) -> dict:
    resp = await client.post(
        f"/api/v1/projects/{project_id}/join-requests",
        headers=auth_headers(token),
        json={"message": "Please let me in"},
    )
    assert resp.status_code == 201, resp.text
    return resp.json()["data"]


async def test_send_join_request_creates_and_notifies_owner(client: AsyncClient):
    owner_token, owner, project = await _setup_owner_and_project(client, "1")
    member_token, _ = await register_and_login(client, email="member1@jr.com")

    jr = await _send_request(client, member_token, project["id"])
    assert jr["status"] == "PENDING"
    assert jr["projectId"] == project["id"]

    # Owner should have a notification
    notif_resp = await client.get("/api/v1/notifications", headers=auth_headers(owner_token))
    assert notif_resp.status_code == 200
    assert len(notif_resp.json()["data"]) >= 1


async def test_send_join_request_already_member_returns_400(client: AsyncClient):
    owner_token, _, project = await _setup_owner_and_project(client, "2")
    member_token, _ = await register_and_login(client, email="member2@jr.com")

    # Send and approve
    await _send_request(client, member_token, project["id"])
    reqs = await client.get(
        f"/api/v1/projects/{project['id']}/join-requests",
        headers=auth_headers(owner_token),
    )
    req_id = reqs.json()["data"][0]["id"]
    await client.put(
        f"/api/v1/projects/{project['id']}/join-requests/{req_id}",
        headers=auth_headers(owner_token),
        json={"status": "APPROVED"},
    )

    # Try to join again as an existing member
    resp = await client.post(
        f"/api/v1/projects/{project['id']}/join-requests",
        headers=auth_headers(member_token),
        json={"message": "Again"},
    )
    assert resp.status_code == 400


async def test_send_join_request_pending_exists_returns_400(client: AsyncClient):
    _, _, project = await _setup_owner_and_project(client, "3")
    member_token, _ = await register_and_login(client, email="member3@jr.com")

    await _send_request(client, member_token, project["id"])
    resp = await client.post(
        f"/api/v1/projects/{project['id']}/join-requests",
        headers=auth_headers(member_token),
        json={"message": "Duplicate"},
    )
    assert resp.status_code == 400


async def test_get_project_requests_owner_only(client: AsyncClient):
    owner_token, _, project = await _setup_owner_and_project(client, "4")
    member_token, _ = await register_and_login(client, email="member4@jr.com")
    await _send_request(client, member_token, project["id"])

    resp = await client.get(
        f"/api/v1/projects/{project['id']}/join-requests",
        headers=auth_headers(owner_token),
    )
    assert resp.status_code == 200
    assert len(resp.json()["data"]) == 1


async def test_get_project_requests_non_owner_returns_403(client: AsyncClient):
    _, _, project = await _setup_owner_and_project(client, "5")
    other_token, _ = await register_and_login(client, email="other5@jr.com")

    resp = await client.get(
        f"/api/v1/projects/{project['id']}/join-requests",
        headers=auth_headers(other_token),
    )
    assert resp.status_code == 403


async def test_membership_status_none_for_non_member(client: AsyncClient):
    _, _, project = await _setup_owner_and_project(client, "6")
    other_token, _ = await register_and_login(client, email="other6@jr.com")

    resp = await client.get(
        f"/api/v1/projects/{project['id']}/membership-status",
        headers=auth_headers(other_token),
    )
    assert resp.status_code == 200
    assert resp.json()["data"]["status"] == "NONE"


async def test_membership_status_pending_after_request(client: AsyncClient):
    _, _, project = await _setup_owner_and_project(client, "7")
    member_token, _ = await register_and_login(client, email="member7@jr.com")
    await _send_request(client, member_token, project["id"])

    resp = await client.get(
        f"/api/v1/projects/{project['id']}/membership-status",
        headers=auth_headers(member_token),
    )
    assert resp.json()["data"]["status"] == "PENDING"


async def test_membership_status_member_after_approval(client: AsyncClient):
    owner_token, _, project = await _setup_owner_and_project(client, "8")
    member_token, _ = await register_and_login(client, email="member8@jr.com")
    await _send_request(client, member_token, project["id"])

    reqs = await client.get(
        f"/api/v1/projects/{project['id']}/join-requests",
        headers=auth_headers(owner_token),
    )
    req_id = reqs.json()["data"][0]["id"]
    await client.put(
        f"/api/v1/projects/{project['id']}/join-requests/{req_id}",
        headers=auth_headers(owner_token),
        json={"status": "APPROVED"},
    )

    resp = await client.get(
        f"/api/v1/projects/{project['id']}/membership-status",
        headers=auth_headers(member_token),
    )
    assert resp.json()["data"]["status"] == "MEMBER"


async def test_approve_join_request_adds_member_and_notifies(client: AsyncClient):
    owner_token, _, project = await _setup_owner_and_project(client, "9")
    member_token, member = await register_and_login(client, email="member9@jr.com")
    await _send_request(client, member_token, project["id"])

    reqs = await client.get(
        f"/api/v1/projects/{project['id']}/join-requests",
        headers=auth_headers(owner_token),
    )
    req_id = reqs.json()["data"][0]["id"]
    resp = await client.put(
        f"/api/v1/projects/{project['id']}/join-requests/{req_id}",
        headers=auth_headers(owner_token),
        json={"status": "APPROVED"},
    )
    assert resp.status_code == 200
    assert resp.json()["data"]["status"] == "APPROVED"

    # Member should have a notification
    notif_resp = await client.get("/api/v1/notifications", headers=auth_headers(member_token))
    assert any("approved" in n["title"].lower() for n in notif_resp.json()["data"])


async def test_reject_join_request_notifies_user(client: AsyncClient):
    owner_token, _, project = await _setup_owner_and_project(client, "10")
    member_token, _ = await register_and_login(client, email="member10@jr.com")
    await _send_request(client, member_token, project["id"])

    reqs = await client.get(
        f"/api/v1/projects/{project['id']}/join-requests",
        headers=auth_headers(owner_token),
    )
    req_id = reqs.json()["data"][0]["id"]
    resp = await client.put(
        f"/api/v1/projects/{project['id']}/join-requests/{req_id}",
        headers=auth_headers(owner_token),
        json={"status": "REJECTED"},
    )
    assert resp.status_code == 200
    assert resp.json()["data"]["status"] == "REJECTED"

    notif_resp = await client.get("/api/v1/notifications", headers=auth_headers(member_token))
    assert len(notif_resp.json()["data"]) >= 1


async def test_review_already_reviewed_request_returns_400(client: AsyncClient):
    owner_token, _, project = await _setup_owner_and_project(client, "11")
    member_token, _ = await register_and_login(client, email="member11@jr.com")
    await _send_request(client, member_token, project["id"])

    reqs = await client.get(
        f"/api/v1/projects/{project['id']}/join-requests",
        headers=auth_headers(owner_token),
    )
    req_id = reqs.json()["data"][0]["id"]
    await client.put(
        f"/api/v1/projects/{project['id']}/join-requests/{req_id}",
        headers=auth_headers(owner_token),
        json={"status": "APPROVED"},
    )
    resp = await client.put(
        f"/api/v1/projects/{project['id']}/join-requests/{req_id}",
        headers=auth_headers(owner_token),
        json={"status": "REJECTED"},
    )
    assert resp.status_code == 400


async def test_review_join_request_non_owner_returns_403(client: AsyncClient):
    owner_token, _, project = await _setup_owner_and_project(client, "12")
    member_token, _ = await register_and_login(client, email="member12@jr.com")
    other_token, _ = await register_and_login(client, email="other12@jr.com")
    await _send_request(client, member_token, project["id"])

    reqs = await client.get(
        f"/api/v1/projects/{project['id']}/join-requests",
        headers=auth_headers(owner_token),
    )
    req_id = reqs.json()["data"][0]["id"]
    resp = await client.put(
        f"/api/v1/projects/{project['id']}/join-requests/{req_id}",
        headers=auth_headers(other_token),
        json={"status": "APPROVED"},
    )
    assert resp.status_code == 403


async def test_cancel_pending_join_request(client: AsyncClient):
    _, _, project = await _setup_owner_and_project(client, "13")
    member_token, _ = await register_and_login(client, email="member13@jr.com")
    jr = await _send_request(client, member_token, project["id"])

    resp = await client.delete(f"/api/v1/join-requests/{jr['id']}", headers=auth_headers(member_token))
    assert resp.status_code == 200


async def test_cancel_non_pending_request_returns_400(client: AsyncClient):
    owner_token, _, project = await _setup_owner_and_project(client, "14")
    member_token, _ = await register_and_login(client, email="member14@jr.com")
    jr = await _send_request(client, member_token, project["id"])

    # Approve it first
    reqs = await client.get(
        f"/api/v1/projects/{project['id']}/join-requests",
        headers=auth_headers(owner_token),
    )
    req_id = reqs.json()["data"][0]["id"]
    await client.put(
        f"/api/v1/projects/{project['id']}/join-requests/{req_id}",
        headers=auth_headers(owner_token),
        json={"status": "APPROVED"},
    )

    resp = await client.delete(
        f"/api/v1/join-requests/{jr['id']}",
        headers=auth_headers(member_token),
    )
    assert resp.status_code == 400


async def test_cancel_different_user_request_returns_403(client: AsyncClient):
    _, _, project = await _setup_owner_and_project(client, "15")
    member_token, _ = await register_and_login(client, email="member15@jr.com")
    other_token, _ = await register_and_login(client, email="other15@jr.com")
    jr = await _send_request(client, member_token, project["id"])

    resp = await client.delete(
        f"/api/v1/join-requests/{jr['id']}",
        headers=auth_headers(other_token),
    )
    assert resp.status_code == 403


async def test_toggle_interest_on(client: AsyncClient):
    _, _, project = await _setup_owner_and_project(client, "16")
    user_token, _ = await register_and_login(client, email="user16@jr.com")

    resp = await client.post(
        f"/api/v1/projects/{project['id']}/interest",
        headers=auth_headers(user_token),
    )
    assert resp.status_code == 200
    assert resp.json()["data"]["interested"] is True


async def test_toggle_interest_off(client: AsyncClient):
    _, _, project = await _setup_owner_and_project(client, "17")
    user_token, _ = await register_and_login(client, email="user17@jr.com")

    await client.post(
        f"/api/v1/projects/{project['id']}/interest",
        headers=auth_headers(user_token),
    )
    resp = await client.post(
        f"/api/v1/projects/{project['id']}/interest",
        headers=auth_headers(user_token),
    )
    assert resp.status_code == 200
    assert resp.json()["data"]["interested"] is False


async def test_send_join_request_as_owner_returns_400(client: AsyncClient):
    owner_token, _, project = await _setup_owner_and_project(client, "18")
    resp = await client.post(
        f"/api/v1/projects/{project['id']}/join-requests",
        headers=auth_headers(owner_token),
        json={"message": "joining my own project"},
    )
    assert resp.status_code == 400


async def test_send_join_request_full_team_returns_400(client: AsyncClient):
    # Create a project with size 2: owner fills slot 1
    owner_token, _, project = await _setup_owner_and_project(client, "19")
    await client.put(
        f"/api/v1/projects/{project['id']}",
        headers=auth_headers(owner_token),
        json={"max_team_size": 2},
    )
    # Approve one member to fill slot 2
    member_token, _ = await register_and_login(client, email="member19@jr.com")
    jr = await _send_request(client, member_token, project["id"])
    await client.put(
        f"/api/v1/projects/{project['id']}/join-requests/{jr['id']}",
        headers=auth_headers(owner_token),
        json={"status": "APPROVED"},
    )
    # Third person should be blocked
    third_token, _ = await register_and_login(client, email="third19@jr.com")
    resp = await client.post(
        f"/api/v1/projects/{project['id']}/join-requests",
        headers=auth_headers(third_token),
        json={"message": "team full"},
    )
    assert resp.status_code == 400


async def test_delete_interest_removes_bookmark(client: AsyncClient):
    _, _, project = await _setup_owner_and_project(client, "20")
    user_token, _ = await register_and_login(client, email="user20@jr.com")

    await client.post(
        f"/api/v1/projects/{project['id']}/interest",
        headers=auth_headers(user_token),
    )
    resp = await client.delete(
        f"/api/v1/projects/{project['id']}/interest",
        headers=auth_headers(user_token),
    )
    assert resp.status_code == 200