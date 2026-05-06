import pytest
from httpx import AsyncClient

from app.models.skill import Skill
from tests.conftest import auth_headers, register_and_login

_PROJECT_BODY = {
    "title": "CollabHub Demo",
    "description": "A demo project for testing",
    "max_team_size": 5,
}


async def _create_project(client: AsyncClient, token: str, **overrides) -> dict:
    body = {**_PROJECT_BODY, **overrides}
    resp = await client.post("/api/v1/projects", headers=auth_headers(token), json=body)
    assert resp.status_code == 201, resp.text
    return resp.json()["data"]


async def test_create_project_owner_auto_added_as_member(client: AsyncClient):
    token, user = await register_and_login(client)
    project = await _create_project(client, token)
    assert project["ownerId"] == user["id"]
    member_roles = {m["userId"]: m["role"] for m in project["members"]}
    assert user["id"] in member_roles
    assert member_roles[user["id"]] == "Owner"


async def test_create_project_without_token_returns_401(client: AsyncClient):
    resp = await client.post("/api/v1/projects", json=_PROJECT_BODY)
    assert resp.status_code == 401


async def test_list_projects_returns_paged_list(client: AsyncClient):
    token, _ = await register_and_login(client)
    await _create_project(client, token)
    resp = await client.get("/api/v1/projects")
    assert resp.status_code == 200
    body = resp.json()["data"]
    assert "content" in body
    assert body["totalElements"] >= 1


async def test_list_projects_filter_q(client: AsyncClient):
    token, _ = await register_and_login(client)
    await _create_project(client, token, title="React Frontend App", description="React stuff")
    await _create_project(client, token, title="Python Backend", description="Python stuff")
    resp = await client.get("/api/v1/projects?q=React")
    assert resp.status_code == 200
    titles = [p["title"] for p in resp.json()["data"]["content"]]
    assert any("React" in t for t in titles)
    assert all("Python" not in t for t in titles)


async def test_list_projects_filter_skill_ids(client: AsyncClient, seeded_skills: list[Skill]):
    token, _ = await register_and_login(client)
    skill = seeded_skills[0]
    await _create_project(client, token, skill_ids=[skill.id])
    await _create_project(client, token, title="Unrelated Project", description="No skills")
    resp = await client.get(f"/api/v1/projects?skill_ids={skill.id}")
    assert resp.status_code == 200
    results = resp.json()["data"]["content"]
    assert len(results) == 1


async def test_list_projects_filter_status(client: AsyncClient):
    token, _ = await register_and_login(client)
    project = await _create_project(client, token)
    await client.put(
        f"/api/v1/projects/{project['id']}",
        headers=auth_headers(token),
        json={"status": "IN_PROGRESS"},
    )
    resp = await client.get("/api/v1/projects?status=IN_PROGRESS")
    assert resp.status_code == 200
    assert resp.json()["data"]["totalElements"] >= 1


async def test_list_projects_filter_school(client: AsyncClient):
    token, _ = await register_and_login(client)
    # Set school on user profile
    await client.put(
        "/api/v1/users/me",
        headers=auth_headers(token),
        json={"school_name": "MIT"},
    )
    await _create_project(client, token)
    resp = await client.get("/api/v1/projects?school=MIT")
    assert resp.status_code == 200
    assert resp.json()["data"]["totalElements"] >= 1


async def test_get_project_by_id_returns_detail(client: AsyncClient):
    token, _ = await register_and_login(client)
    project = await _create_project(client, token)
    resp = await client.get(f"/api/v1/projects/{project['id']}")
    assert resp.status_code == 200
    assert resp.json()["data"]["id"] == project["id"]


async def test_get_project_unknown_id_returns_404(client: AsyncClient):
    resp = await client.get("/api/v1/projects/99999")
    assert resp.status_code == 404


async def test_get_project_members_returns_list(client: AsyncClient):
    token, user = await register_and_login(client)
    project = await _create_project(client, token)
    resp = await client.get(f"/api/v1/projects/{project['id']}/members")
    assert resp.status_code == 200
    members = resp.json()["data"]
    assert any(m["userId"] == user["id"] for m in members)


async def test_update_project_owner_succeeds(client: AsyncClient):
    token, _ = await register_and_login(client)
    project = await _create_project(client, token)
    resp = await client.put(
        f"/api/v1/projects/{project['id']}",
        headers=auth_headers(token),
        json={"title": "Updated Title"},
    )
    assert resp.status_code == 200
    assert resp.json()["data"]["title"] == "Updated Title"


async def test_update_project_non_owner_returns_403(client: AsyncClient):
    owner_token, _ = await register_and_login(client, email="owner@example.com")
    other_token, _ = await register_and_login(client, email="other@example.com")
    project = await _create_project(client, owner_token)
    resp = await client.put(
        f"/api/v1/projects/{project['id']}",
        headers=auth_headers(other_token),
        json={"title": "Hacked Title"},
    )
    assert resp.status_code == 403


async def test_delete_project_owner_succeeds(client: AsyncClient):
    token, _ = await register_and_login(client)
    project = await _create_project(client, token)
    resp = await client.delete(
        f"/api/v1/projects/{project['id']}",
        headers=auth_headers(token),
    )
    assert resp.status_code == 200
    # Verify it's gone
    assert (await client.get(f"/api/v1/projects/{project['id']}")).status_code == 404


async def test_delete_project_non_owner_returns_403(client: AsyncClient):
    owner_token, _ = await register_and_login(client, email="owner2@example.com")
    other_token, _ = await register_and_login(client, email="other2@example.com")
    project = await _create_project(client, owner_token)
    resp = await client.delete(
        f"/api/v1/projects/{project['id']}",
        headers=auth_headers(other_token),
    )
    assert resp.status_code == 403


async def test_my_owned_projects_returns_only_owned(client: AsyncClient):
    token, _ = await register_and_login(client)
    await _create_project(client, token, title="My Project")
    resp = await client.get("/api/v1/projects/me/owned", headers=auth_headers(token))
    assert resp.status_code == 200
    assert len(resp.json()["data"]) >= 1


async def test_my_joined_projects_excludes_owned(client: AsyncClient):
    owner_token, owner = await register_and_login(client, email="owner3@example.com")
    member_token, member = await register_and_login(client, email="member3@example.com")
    project = await _create_project(client, owner_token)

    # Owner approves member via join request
    await client.post(
        f"/api/v1/projects/{project['id']}/join-requests",
        headers=auth_headers(member_token),
        json={"message": "Please let me join"},
    )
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

    # Member's "joined" list should contain the project, owner's should not
    member_resp = await client.get("/api/v1/projects/me/joined", headers=auth_headers(member_token))
    owner_resp = await client.get("/api/v1/projects/me/joined", headers=auth_headers(owner_token))
    assert any(p["id"] == project["id"] for p in member_resp.json()["data"])
    assert not any(p["id"] == project["id"] for p in owner_resp.json()["data"])


async def test_my_interested_projects_returns_bookmarked(client: AsyncClient):
    token, _ = await register_and_login(client)
    project = await _create_project(client, token)
    await client.post(
        f"/api/v1/projects/{project['id']}/interest",
        headers=auth_headers(token),
    )
    resp = await client.get("/api/v1/projects/me/interested", headers=auth_headers(token))
    assert resp.status_code == 200
    assert any(p["id"] == project["id"] for p in resp.json()["data"])


async def test_leave_project_non_owner_succeeds(client: AsyncClient):
    owner_token, _ = await register_and_login(client, email="owner4@example.com")
    member_token, member = await register_and_login(client, email="member4@example.com")
    project = await _create_project(client, owner_token)

    # Join the project
    await client.post(
        f"/api/v1/projects/{project['id']}/join-requests",
        headers=auth_headers(member_token),
        json={"message": "Hi"},
    )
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
        f"/api/v1/projects/{project['id']}/members/me",
        headers=auth_headers(member_token),
    )
    assert resp.status_code == 200


async def test_leave_project_as_owner_returns_403(client: AsyncClient):
    token, _ = await register_and_login(client)
    project = await _create_project(client, token)
    resp = await client.delete(
        f"/api/v1/projects/{project['id']}/members/me",
        headers=auth_headers(token),
    )
    assert resp.status_code == 403


async def test_remove_member_owner_only(client: AsyncClient):
    owner_token, _ = await register_and_login(client, email="owner5@example.com")
    member_token, member = await register_and_login(client, email="member5@example.com")
    project = await _create_project(client, owner_token)

    await client.post(
        f"/api/v1/projects/{project['id']}/join-requests",
        headers=auth_headers(member_token),
        json={"message": "Hi"},
    )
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
        f"/api/v1/projects/{project['id']}/members/{member['id']}",
        headers=auth_headers(owner_token),
    )
    assert resp.status_code == 200
    member_ids = [m["userId"] for m in resp.json()["data"]["members"]]
    assert member["id"] not in member_ids


async def test_remove_member_non_owner_returns_403(client: AsyncClient):
    owner_token, _ = await register_and_login(client, email="owner6@example.com")
    member_token, member = await register_and_login(client, email="member6@example.com")
    other_token, other = await register_and_login(client, email="other6@example.com")
    project = await _create_project(client, owner_token)

    resp = await client.delete(
        f"/api/v1/projects/{project['id']}/members/{member['id']}",
        headers=auth_headers(other_token),
    )
    assert resp.status_code == 403