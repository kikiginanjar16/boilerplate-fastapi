import pytest


@pytest.mark.anyio
async def test_create_and_read_item(client):
    response = await client.post("/api/items", json={"name": "Sample", "description": "Demo"})
    assert response.status_code == 201
    payload = response.json()
    assert payload["name"] == "Sample"

    item_id = payload["id"]
    response = await client.get(f"/api/items/{item_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["description"] == "Demo"


@pytest.mark.anyio
async def test_update_and_delete_item(client):
    response = await client.post("/api/items", json={"name": "ToUpdate"})
    item_id = response.json()["id"]

    response = await client.patch(f"/api/items/{item_id}", json={"description": "Updated"})
    assert response.status_code == 200
    assert response.json()["description"] == "Updated"

    response = await client.delete(f"/api/items/{item_id}")
    assert response.status_code == 204

    response = await client.get(f"/api/items/{item_id}")
    assert response.status_code == 404
