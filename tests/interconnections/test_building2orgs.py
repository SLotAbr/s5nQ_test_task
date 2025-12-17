import pytest
import urllib
from httpx import AsyncClient
from tests.utils import (
    _enable_security_header, 
    create_fake_building, 
    create_fake_org,
)


@pytest.mark.asyncio
async def test_building2orgs_connection(client: AsyncClient) -> None:
    await _enable_security_header(client)
    fake_building1 = create_fake_building()
    fake_building2 = create_fake_building()
    await client.post("/buildings/", json=fake_building1)
    await client.post("/buildings/", json=fake_building2)
    response = await client.get("/buildings/")
    assert response.status_code == 200
    assert len(response.json()) == 2
    # buildings have no orgs yet
    assert len(response.json()[0]["orgs"]) == 0
    assert len(response.json()[1]["orgs"]) == 0
    fake_org1 = create_fake_org()
    fake_org2 = create_fake_org({"building_id": 1})
    fake_org3 = create_fake_org({"building_id": 1})
    fake_org4 = create_fake_org({"building_id": 2})
    fake_org5 = create_fake_org({"building_id": 4})
    # create a fake org, provide no building_id data
    response = await client.post("/orgs/", json=fake_org1)
    assert response.status_code == 201
    assert response.json()["building_id"] == None
    # create fake orgs assigned to one building
    response = await client.post("/orgs/", json=fake_org2)
    assert response.status_code == 201
    response = await client.post("/orgs/", json=fake_org3)
    assert response.status_code == 201
    # create a fake org assigned to another building
    response = await client.post("/orgs/", json=fake_org4)
    assert response.status_code == 201
    # create a fake org, but use an undefined building
    response = await client.post("/orgs/", json=fake_org5)
    assert response.status_code == 404 # "Building with given id is not found"
    response = await client.get("/orgs/list")
    assert response.status_code == 200
    assert len(response.json()) == 4
    # building2org interface
    response = await client.get("/buildings/1")
    assert response.status_code == 200
    assert response.json()["orgs"][0]["title"] == fake_org2["title"]
    assert response.json()["orgs"][1]["title"] == fake_org3["title"]
    response = await client.get("/buildings/2")
    assert response.status_code == 200
    assert response.json()["orgs"][0]["title"] == fake_org4["title"]
    response = await client.get("/buildings/housing_orgs/1")
    assert response.status_code == 200
    assert len(response.json()) == 2
    assert response.json()[1]["title"] == fake_org3["title"]
    response = await client.get("/buildings/housing_orgs/2")
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["title"] == fake_org4["title"]
    response = await client.get("/buildings/housing_orgs/4")
    assert response.status_code == 404
    # PATCH
    patch_data = {"building_id": fake_org4["building_id"]} 
    response = await client.patch("/orgs/2", json=patch_data) # building_id: 1 -> 2
    assert response.status_code == 200
    assert response.json()["id"] == 2
    assert response.json()["building_id"] == 2
    response = await client.get("/buildings/housing_orgs/1")
    assert response.status_code == 200
    assert len(response.json()) == 1
    response = await client.get("/buildings/housing_orgs/2")
    assert response.status_code == 200
    assert len(response.json()) == 2
    patch_data = {"building_id": fake_org2["building_id"]} 
    response = await client.patch("/orgs/2", json=patch_data)
    assert response.status_code == 200
    assert response.json()["id"] == 2
    assert response.json()["building_id"] == fake_org2["building_id"]
    response = await client.get("/buildings/housing_orgs/1")
    assert response.status_code == 200
    assert len(response.json()) == 2
    # DELETE (org2building)
    response = await client.delete("/orgs/2")
    assert response.status_code == 204
    response = await client.get("/buildings/housing_orgs/1")
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["title"] == fake_org3["title"]
    response = await client.delete("/orgs/3")
    assert response.status_code == 204
    response = await client.get("/buildings/housing_orgs/1")
    assert response.status_code == 200
    assert len(response.json()) == 0
    # DELETE (building2org)
    response = await client.delete("/buildings/2")
    assert response.status_code == 204
    data = {"id": 4}
    path_query = urllib.parse.urlencode(data)
    response = await client.get("/orgs/?"+path_query)
    assert response.status_code == 200
    assert response.json()["building_id"] == None
