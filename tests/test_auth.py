from uuid import uuid4

import pytest


@pytest.mark.anyio
async def test_login_and_me_flow(client):
    email = f"user-{uuid4().hex[:8]}@example.com"
    password = "StrongPass123"

    create_response = await client.post(
        "/api/users",
        json={"email": email, "password": password, "is_active": True, "role_ids": []},
    )
    assert create_response.status_code == 201

    login_response = await client.post(
        "/api/auth/login",
        data={"username": email, "password": password},
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]

    me_response = await client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert me_response.status_code == 200
    payload = me_response.json()
    assert payload["email"] == email
    assert payload["roles"] == []


@pytest.mark.anyio
async def test_role_assignment_cycle(client):
    email = f"admin-{uuid4().hex[:8]}@example.com"
    password = "AnotherStrong123"

    create_response = await client.post(
        "/api/users",
        json={"email": email, "password": password, "is_active": True, "role_ids": []},
    )
    assert create_response.status_code == 201
    user_id = create_response.json()["id"]

    login_response = await client.post(
        "/api/auth/login",
        data={"username": email, "password": password},
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    permission_response = await client.post(
        "/api/permissions",
        json={"name": f"manage-{uuid4().hex[:4]}", "description": "manage"},
        headers=headers,
    )
    assert permission_response.status_code == 201
    permission_id = permission_response.json()["id"]

    role_response = await client.post(
        "/api/roles",
        json={
            "name": f"role-{uuid4().hex[:4]}",
            "description": "admin role",
            "permission_ids": [permission_id],
        },
        headers=headers,
    )
    assert role_response.status_code == 201
    role_payload = role_response.json()
    role_id = role_payload["id"]

    update_response = await client.patch(
        f"/api/users/{user_id}",
        json={"role_ids": [role_id]},
        headers=headers,
    )
    assert update_response.status_code == 200
    assert update_response.json()["roles"] == [role_payload["name"]]

    me_response = await client.get("/api/auth/me", headers=headers)
    assert me_response.status_code == 200
    assert role_payload["name"] in me_response.json()["roles"]