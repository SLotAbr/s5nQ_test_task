import pytest
import urllib
from httpx import AsyncClient
from tests.utils import _enable_security_header, create_fake_building


@pytest.mark.asyncio
async def test_building_model(client: AsyncClient) -> None:
    await _enable_security_header(client)
    fake_building1 = create_fake_building()
    fake_building2 = create_fake_building()
    # POST
    response = await client.post("/buildings/", json=fake_building1)
    assert response.status_code == 201
    response = await client.post("/buildings/", json=fake_building2)
    assert response.status_code == 201
    response = await client.post("/buildings/", json={})
    assert response.status_code == 422
    # GET
    response = await client.get("/buildings/")
    assert response.status_code == 200
    assert len(response.json()) == 2
    assert response.json()[0]["id"] == 1
    assert response.json()[0]["address"] == fake_building1["address"]
    assert response.json()[0]["latitude"] == fake_building1["latitude"]
    assert response.json()[0]["longitude"] == fake_building1["longitude"]
    assert response.json()[1]["id"] == 2
    assert response.json()[1]["address"] == fake_building2["address"]
    assert response.json()[1]["latitude"] == fake_building2["latitude"]
    assert response.json()[1]["longitude"] == fake_building2["longitude"]
    response = await client.get("/buildings/2")
    assert response.status_code == 200
    assert response.json()["id"] == 2
    # PATCH
    patch_data = {"address": fake_building1["address"], "longitude":fake_building1["longitude"]}
    response = await client.patch("/buildings/2", json=patch_data)
    assert response.status_code == 200
    assert response.json()["id"] == 2
    assert response.json()["address"] == fake_building1["address"]
    assert response.json()["longitude"] == fake_building1["longitude"]
    response = await client.patch("/buildings/2", json=fake_building2)
    assert response.status_code == 200
    assert response.json()["address"] == fake_building2["address"]
    # DELETE
    response = await client.delete("/buildings/1")
    assert response.status_code == 204
    response = await client.get("/buildings/")
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["id"] == 2
    assert response.json()[0]["address"] == fake_building2["address"]


@pytest.mark.asyncio
async def test_building_geosearch(client: AsyncClient) -> None:
    await _enable_security_header(client)
    fake_building1 = create_fake_building({"latitude": 1, "longitude": 1})
    fake_building2 = create_fake_building({"latitude": 1, "longitude": 1.2})
    fake_building3 = create_fake_building({"latitude": 2, "longitude": 2})
    fake_building4 = create_fake_building({"latitude": 3, "longitude": 3})
    response = await client.post("/buildings/", json=fake_building1)
    assert response.status_code == 201
    response = await client.post("/buildings/", json=fake_building2)
    assert response.status_code == 201
    response = await client.post("/buildings/", json=fake_building3)
    assert response.status_code == 201
    response = await client.post("/buildings/", json=fake_building4)
    assert response.status_code == 201
    data = {"latitude": 0, "longitude": 0, "square_size": 1}
    path_query = urllib.parse.urlencode(data)
    response = await client.get("buildings/geosearch/?"+path_query)
    assert response.status_code == 200
    assert len(response.json()) == 1
    data = {"latitude": 0, "longitude": 0, "square_size": 2}
    path_query = urllib.parse.urlencode(data)
    response = await client.get("buildings/geosearch/?"+path_query)
    assert response.status_code == 200
    assert len(response.json()) == 3
    # negative square_size size
    data = {"latitude": 0, "longitude": 0, "square_size": -2}
    path_query = urllib.parse.urlencode(data)
    response = await client.get("buildings/geosearch/?"+path_query)
    assert response.status_code == 422
    # precise coordinates
    data = {"latitude": 3, "longitude": 3, "square_size": 0}
    path_query = urllib.parse.urlencode(data)
    response = await client.get("buildings/geosearch/?"+path_query)
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["address"] == fake_building4["address"]
