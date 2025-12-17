import pytest
from httpx import AsyncClient
from tests.utils import _enable_security_header, create_fake_activity


@pytest.mark.asyncio
async def test_basic_activity_model(client: AsyncClient) -> None:
    await _enable_security_header(client)
    fake_activity1 = create_fake_activity()
    fake_activity2 = create_fake_activity()
    fake_activity3 = create_fake_activity()
    fake_activity4 = create_fake_activity()
    fake_activity5 = create_fake_activity()
    # POST
    response = await client.post("/activities/", json=fake_activity1)
    assert response.status_code == 201
    response = await client.post("/activities/", json=fake_activity2)
    assert response.status_code == 201
    response = await client.post("/activities/", json=fake_activity3)
    assert response.status_code == 201
    response = await client.post("/activities/", json=fake_activity4)
    assert response.status_code == 201
    response = await client.post("/activities/", json=fake_activity5)
    assert response.status_code == 201
    response = await client.post("/activities/", json={})
    assert response.status_code == 422
    # GET
    response = await client.get("/activities/")
    assert response.status_code == 200
    assert len(response.json()) == 5
    assert response.json()[1]["title"] == fake_activity2["title"]
    response = await client.get("/activities/5")
    assert response.status_code == 200
    assert response.json()["id"] == 5
    assert response.json()["title"] == fake_activity5["title"]
    # PATCH
    patch_data = {"title": fake_activity1["title"]}
    response = await client.patch("/activities/5", json=patch_data)
    assert response.status_code == 200
    assert response.json()["id"] == 5
    assert response.json()["title"] == fake_activity1["title"]
    # DELETE
    response = await client.delete("/activities/5")
    assert response.status_code == 204
    response = await client.get("/activities/")
    assert response.status_code == 200
    assert len(response.json()) == 4
    assert response.json()[-1]["id"] == 4


@pytest.mark.asyncio
async def test_self_referential_activity_model(client: AsyncClient) -> None:
    await _enable_security_header(client)
    fake_activity1 = create_fake_activity()
    fake_activity2 = create_fake_activity({"parent_id": 1})
    fake_activity3 = create_fake_activity({"parent_id": 2})
    fake_activity4 = create_fake_activity({"parent_id": 3})
    fake_activity5 = create_fake_activity()
    # POST
    response = await client.post("/activities/", json=fake_activity1)
    assert response.status_code == 201
    assert response.json()["parent_id"] == None
    response = await client.post("/activities/", json=fake_activity2)
    assert response.status_code == 201
    assert response.json()["parent_id"] == 1
    response = await client.post("/activities/", json=fake_activity3)
    assert response.status_code == 201
    assert response.json()["parent_id"] == 2
    response = await client.post("/activities/", json=fake_activity4)
    assert response.status_code == 422 # "Maximum parent depth is reached"
    response = await client.post("/activities/", json=fake_activity5) # id = 4
    assert response.status_code == 201
    assert response.json()["parent_id"] == None
    response = await client.get("/activities/")
    assert response.status_code == 200
    assert len(response.json()) == 4
    # PATCH
    patch_data = {"parent_id": 3}
    response = await client.patch("/activities/1", json=patch_data)
    assert response.status_code == 422
    patch_data = {"parent_id": 2}
    response = await client.patch("/activities/1", json=patch_data)
    assert response.status_code == 422 # Circular dependency
    patch_data = {"parent_id": 1}
    response = await client.patch("/activities/4", json=patch_data)
    assert response.status_code == 200
    assert response.json()["parent_id"] == 1
    # DELETE & GET
    response = await client.delete("/activities/1")
    assert response.status_code == 204
    response = await client.get("/activities/")
    assert response.status_code == 200
    assert len(response.json()) == 3
    assert response.json()[0]["id"] == 2
    assert response.json()[0]["parent_id"] == None
    assert response.json()[1]["id"] == 3
    assert response.json()[1]["parent_id"] == 2
    assert response.json()[-1]["id"] == 4
    assert response.json()[-1]["parent_id"] == None
