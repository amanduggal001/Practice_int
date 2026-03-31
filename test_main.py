from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_root():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_get_items_empty():
    response = client.get("/api/v1/items")
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert "count" in data


def test_create_item():
    response = client.post("/api/v1/items?name=TestItem&description=A+test+item")
    assert response.status_code == 200
    data = response.json()
    assert data["item"]["name"] == "TestItem"
    assert data["item"]["description"] == "A test item"
