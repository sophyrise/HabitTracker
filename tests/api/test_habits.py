import pytest
from fastapi.testclient import TestClient

from habits.core.habits import HabitType


@pytest.fixture
def habit_data():
    return {
        "name": "Drink Water",
        "description": "Drink 8 glasses of water daily",
        "category": "Health",
        "habit_type": HabitType.BOOLEAN,
        "target_value": None,
    }


def test_create_habit(api: TestClient, habit_data: dict):
    response = api.post("/habits", json=habit_data)
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == habit_data["name"]
    assert data["description"] == habit_data["description"]
    assert data["category"] == habit_data["category"]
    assert data["habit_type"] == habit_data["habit_type"]
    assert "id" in data
    assert "created_at" in data


def test_get_habit(api: TestClient, habit_data: dict):
    create_response = api.post("/habits", json=habit_data)
    habit_id = create_response.json()["id"]

    response = api.get(f"/habits/{habit_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == habit_id
    assert data["name"] == habit_data["name"]


def test_get_nonexistent_habit(api: TestClient):
    response = api.get("/habits/nonexistent-id")
    assert response.status_code == 404


def test_list_habits(api: TestClient, habit_data: dict):
    api.post("/habits", json=habit_data)
    api.post(
        "/habits",
        json={
            **habit_data,
            "name": "Meditate",
            "description": "Meditate for 10 minutes",
        },
    )

    response = api.get("/habits")
    assert response.status_code == 200
    data = response.json()
    assert data["count"] == 2
    assert len(data["habits"]) == 2


def test_update_habit(api: TestClient, habit_data: dict):
    create_response = api.post("/habits", json=habit_data)
    habit_id = create_response.json()["id"]

    update_data = {"name": "Drink More Water", "description": "Drink 10 glasses"}
    response = api.put(f"/habits/{habit_id}", json=update_data)
    assert response.status_code == 200
    assert response.json()["name"] == "Drink More Water"
    assert response.json()["description"] == "Drink 10 glasses"


def test_update_nonexistent_habit(api: TestClient):
    response = api.put("/habits/nonexistent-id", json={"name": "New Name"})
    assert response.status_code == 404


def test_delete_habit(api: TestClient, habit_data: dict):
    create_response = api.post("/habits", json=habit_data)
    habit_id = create_response.json()["id"]

    response = api.delete(f"/habits/{habit_id}")
    assert response.status_code == 204

    response = api.get(f"/habits/{habit_id}")
    assert response.status_code == 404


def test_delete_nonexistent_habit(api: TestClient):
    response = api.delete("/habits/nonexistent-id")
    assert response.status_code == 404


def test_create_subhabit(api: TestClient, habit_data: dict):
    parent_response = api.post("/habits", json=habit_data)
    parent_id = parent_response.json()["id"]

    subhabit_data = {
        **habit_data,
        "name": "Morning Water",
        "description": "Drink water in the morning",
    }
    response = api.post(f"/habits/{parent_id}/subhabits", json=subhabit_data)
    assert response.status_code == 201
    assert response.json()["parent_id"] == parent_id
    assert response.json()["name"] == "Morning Water"


def test_create_subhabit_nonexistent_parent(api: TestClient, habit_data: dict):
    response = api.post("/habits/nonexistent-id/subhabits", json=habit_data)
    assert response.status_code == 404

