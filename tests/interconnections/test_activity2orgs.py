import pytest
from httpx import AsyncClient
from tests.utils import (
    _enable_security_header, 
    create_fake_org, 
    create_fake_activity
)


@pytest.mark.asyncio
async def test_activity2orgs_connection(client: AsyncClient) -> None:
    await _enable_security_header(client)
    fake_activity1 = create_fake_activity()
    fake_activity2 = create_fake_activity({"parent_id": 1})
    fake_activity3 = create_fake_activity({"parent_id": 2})
    fake_org1 = create_fake_org({"activity_ids": [1]})
    fake_org2 = create_fake_org({"activity_ids": [2]})
    fake_org3 = create_fake_org({"activity_ids": [3]})
    fake_org4 = create_fake_org({"activity_ids": [1,3]})
    response = await client.post("/activities/", json=fake_activity1)
    assert response.status_code == 201
    response = await client.post("/activities/", json=fake_activity2)
    assert response.status_code == 201
    response = await client.post("/activities/", json=fake_activity3)
    assert response.status_code == 201
    # activity without orgs
    response = await client.get("/activities/strict_org_search/1")
    assert response.status_code == 200
    assert len(response.json()) == 0
    response = await client.get("/activities/recursive_org_search/1")
    assert response.status_code == 200
    assert len(response.json()) == 0
    # activity with orgs
    response = await client.post("/orgs/", json=fake_org1)
    assert response.status_code == 201
    response = await client.get("/activities/strict_org_search/1")
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert len(response.json()[0]["activities"]) == 1
    assert response.json()[0]["activities"][0]["title"] == fake_activity1["title"]
    response = await client.get("/activities/recursive_org_search/1")
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert len(response.json()[0]["activities"]) == 1
    assert response.json()[0]["activities"][0]["title"] == fake_activity1["title"]
    # activity with subactivity
    response = await client.post("/orgs/", json=fake_org2)
    assert response.status_code == 201
    response = await client.get("/activities/strict_org_search/2")
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert len(response.json()[0]["activities"]) == 1
    assert response.json()[0]["activities"][0]["title"] == fake_activity2["title"]
    response = await client.get("/activities/recursive_org_search/1")
    assert response.status_code == 200
    assert len(response.json()) == 2
    assert len(response.json()[0]["activities"]) == 1
    assert len(response.json()[1]["activities"]) == 1
    assert response.json()[1]["activities"][0]["title"] == fake_activity2["title"]
    response = await client.get("/activities/recursive_org_search/2")
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert len(response.json()[0]["activities"]) == 1
    assert response.json()[0]["activities"][0]["title"] == fake_activity2["title"]
    # activity with 2 level subactivities
    response = await client.post("/orgs/", json=fake_org3)
    assert response.status_code == 201
    response = await client.get("/activities/strict_org_search/3")
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert len(response.json()[0]["activities"]) == 1
    assert response.json()[0]["activities"][0]["title"] == fake_activity3["title"]
    response = await client.get("/activities/recursive_org_search/1")
    assert response.status_code == 200
    assert len(response.json()) == 3
    assert len(response.json()[0]["activities"]) == 1
    assert len(response.json()[1]["activities"]) == 1
    assert len(response.json()[2]["activities"]) == 1
    assert response.json()[2]["activities"][0]["title"] == fake_activity3["title"]
    response = await client.post("/orgs/", json=fake_org4)
    assert response.status_code == 201
    response = await client.get("/activities/recursive_org_search/1")
    assert response.status_code == 200
    assert len(response.json()) == 4
    # orgs are listed in order of their activity association
    assert response.json()[1]["id"] == 4
    assert len(response.json()[1]["activities"]) == 2
    assert response.json()[1]["activities"][0]["title"] == fake_activity1["title"]
    assert response.json()[1]["activities"][1]["title"] == fake_activity3["title"]
    # DELETE
    response = await client.delete("/activities/1")
    assert response.status_code == 204
    response = await client.get("/activities/strict_org_search/3")
    assert response.status_code == 200
    # org4' activities should be up-to-date
    assert len(response.json()) == 2
    assert response.json()[1]["id"] == 4
    assert len(response.json()[1]["activities"]) == 1
    assert response.json()[1]["activities"][0]["title"] == fake_activity3["title"]
    response = await client.get("/activities/recursive_org_search/3")
    assert response.status_code == 200
    assert len(response.json()) == 2
    assert response.json()[1]["id"] == 4
    assert len(response.json()[1]["activities"]) == 1
    assert response.json()[1]["activities"][0]["title"] == fake_activity3["title"]
