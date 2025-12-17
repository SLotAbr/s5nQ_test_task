import pytest
import urllib
from httpx import AsyncClient
from tests.utils import (
    _enable_security_header, 
    create_fake_org, 
    create_fake_activity
)


@pytest.mark.asyncio
async def test_org2activities_connection(client: AsyncClient) -> None:
    await _enable_security_header(client)
    fake_activity1 = create_fake_activity()
    fake_activity2 = create_fake_activity({"parent_id": 1})
    fake_activity3 = create_fake_activity({"parent_id": 2})
    fake_org1 = create_fake_org()
    fake_org2 = create_fake_org({"activity_ids": [1]})
    fake_org3 = create_fake_org({"activity_ids": [2,3]})
    fake_org4 = create_fake_org({"activity_ids": [3,4]})
    fake_org5 = create_fake_org({"activity_ids": [2,3,2,3]})
    # POST
    response = await client.post("/activities/", json=fake_activity1)
    assert response.status_code == 201
    response = await client.post("/activities/", json=fake_activity2)
    assert response.status_code == 201
    response = await client.post("/activities/", json=fake_activity3)
    assert response.status_code == 201
    response = await client.post("/orgs/", json=fake_org1)
    assert response.status_code == 201
    assert len(response.json()["activities"]) == 0
    response = await client.post("/orgs/", json=fake_org2)
    assert response.status_code == 201
    assert len(response.json()["activities"]) == 1
    assert response.json()["activities"][0]["id"] == 1
    response = await client.post("/orgs/", json=fake_org3)
    assert response.status_code == 201
    assert len(response.json()["activities"]) == 2
    response = await client.post("/orgs/", json=fake_org4)
    assert response.status_code == 404 # "Activity with given id is not found"
    response = await client.post("/orgs/", json=fake_org5)
    assert response.status_code == 201
    # "activities" field doesn't contain duplicates, despite "activity_ids" does
    assert len(response.json()["activities"]) == 2
    assert response.json()["activities"][0]["id"] == 2
    assert response.json()["activities"][1]["id"] == 3
    # GET
    response = await client.get("/orgs/list")
    assert response.status_code == 200
    assert len(response.json()) == 4
    assert response.json()[0]["id"] == 1
    assert response.json()[0]["title"] == fake_org1["title"]
    assert len(response.json()[0]["activities"]) == 0
    data = {"id": 3}
    path_query = urllib.parse.urlencode(data)
    response = await client.get("/orgs/?"+path_query)
    assert response.status_code == 200
    assert response.json()["id"] == 3
    assert response.json()["title"] == fake_org3["title"]
    assert response.json()["phones"] == fake_org3["phones"]
    assert len(response.json()["activities"]) == 2
    assert response.json()["activities"][0]["id"] == 2
    assert response.json()["activities"][1]["id"] == 3
    # PATCH
    patch_data = {"activity_ids": [1]}
    response = await client.patch("/orgs/4", json=patch_data)
    assert response.status_code == 200
    assert response.json()["id"] == 4
    assert len(response.json()["activities"]) == 1
    assert response.json()["activities"][0]["title"] == fake_activity1["title"]
    patch_data = {"activity_ids": [1,3]}
    response = await client.patch("/orgs/4", json=patch_data)
    assert response.status_code == 200
    assert response.json()["id"] == 4
    assert len(response.json()["activities"]) == 2
    assert response.json()["activities"][-1]["title"] == fake_activity3["title"]
    patch_data = {"activity_ids": [5]}
    response = await client.patch("/orgs/4", json=patch_data)
    assert response.status_code == 404
    # DELETE
    response = await client.delete("/activities/1")
    assert response.status_code == 204
    data = {"id": 2}
    path_query = urllib.parse.urlencode(data)
    response = await client.get("/orgs/?"+path_query)
    assert response.status_code == 200
    assert response.json()["id"] == 2
    assert len(response.json()["activities"]) == 0
    data = {"id": 4}
    path_query = urllib.parse.urlencode(data)
    response = await client.get("/orgs/?"+path_query)
    assert response.status_code == 200
    assert response.json()["id"] == 4
    assert len(response.json()["activities"]) == 1
    assert response.json()["activities"][0]["title"] == fake_activity3["title"]
