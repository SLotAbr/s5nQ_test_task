import pytest
import urllib
from httpx import AsyncClient
from tests.utils import _enable_security_header, create_fake_org


@pytest.mark.asyncio
async def test_org_model(client: AsyncClient) -> None:
    await _enable_security_header(client)
    fake_org1 = create_fake_org()
    fake_org2 = create_fake_org()
    fake_org3 = create_fake_org()
    fake_org4 = create_fake_org()
    fake_org5 = create_fake_org()
    # POST
    response = await client.post("/orgs/", json=fake_org1)
    assert response.status_code == 201
    response = await client.post("/orgs/", json=fake_org2)
    assert response.status_code == 201
    response = await client.post("/orgs/", json=fake_org3)
    assert response.status_code == 201
    response = await client.post("/orgs/", json=fake_org4)
    assert response.status_code == 201
    response = await client.post("/orgs/", json=fake_org5)
    assert response.status_code == 201
    response = await client.post("/orgs/", json={})
    assert response.status_code == 422
    # GET
    response = await client.get("/orgs/list")
    assert response.status_code == 200
    assert len(response.json()) == 5
    assert response.json()[3]["id"] == 4
    assert response.json()[3]["title"] == fake_org4["title"]
    assert response.json()[3]["phones"] == fake_org4["phones"]
    data = {"id": 5}
    path_query = urllib.parse.urlencode(data)
    response = await client.get("/orgs/?"+path_query)
    assert response.status_code == 200
    assert response.json()["id"] == 5
    assert response.json()["title"] == fake_org5["title"]
    assert response.json()["phones"] == fake_org5["phones"]
    data = {"title": fake_org3["title"]}
    path_query = urllib.parse.urlencode(data)
    response = await client.get("/orgs/?"+path_query)
    assert response.status_code == 200
    assert response.json()["id"] == 3
    data = {"id": 1, "title": fake_org3["title"]}
    path_query = urllib.parse.urlencode(data)
    response = await client.get("/orgs/?"+path_query)
    assert response.status_code == 404
    response = await client.get("/orgs/")
    assert response.status_code == 422 # No data provided
    # PATCH
    patch_data = {"title": fake_org1["title"]}
    response = await client.patch("/orgs/5", json=patch_data)
    assert response.status_code == 200
    assert response.json()["id"] == 5
    assert response.json()["title"] == fake_org1["title"]
    assert response.json()["phones"] == fake_org5["phones"]
    patch_data = {"phones": fake_org4["phones"]}
    response = await client.patch("/orgs/5", json=patch_data)
    assert response.status_code == 200
    assert response.json()["id"] == 5
    assert response.json()["title"] == fake_org1["title"]
    assert response.json()["phones"] == fake_org4["phones"]
    # DELETE
    response = await client.delete("/orgs/2")
    assert response.status_code == 204
    response = await client.get("/orgs/list")
    assert response.status_code == 200
    assert len(response.json()) == 4
    assert response.json()[1]["id"] == 3
    assert response.json()[1]["title"] == fake_org3["title"]
