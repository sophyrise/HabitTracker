from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient

from habits.core.habits import Habit, HabitType
from habits.core.logs import Log
from habits.infra.in_memory.storage import InMemory


@pytest.fixture
def habit_data():
    return {
        "name": "Exercise",
        "description": "Exercise daily",
        "category": "Health",
        "habit_type": HabitType.BOOLEAN,
    }


@pytest.fixture
def habit(api: TestClient, storage: InMemory, habit_data: dict):
    from datetime import date

    habit = Habit(
        id="test-habit-1",
        name=habit_data["name"],
        description=habit_data["description"],
        category=habit_data["category"],
        habit_type=habit_data["habit_type"],
        target_value=None,
        created_at=date.today(),
    )
    storage.habits().create(habit)
    return habit


def test_create_log(api: TestClient, storage: InMemory, habit: Habit):
    log_data = {
        "date": date.today().isoformat(),
        "value": 1,
        "completed": True,
    }
    response = api.post(f"/habits/{habit.id}/logs", json=log_data)
    assert response.status_code == 201
    data = response.json()
    assert data["habit_id"] == habit.id
    assert data["completed"] is True
    assert data["value"] == 1


def test_create_log_nonexistent_habit(api: TestClient):
    log_data = {
        "date": date.today().isoformat(),
        "value": 1,
        "completed": True,
    }
    response = api.post("/habits/nonexistent-id/logs", json=log_data)
    assert response.status_code == 404


def test_list_logs(api: TestClient, storage: InMemory, habit: Habit):
    today = date.today()
    yesterday = today - timedelta(days=1)

    log1 = Log(
        id="log-1",
        habit_id=habit.id,
        date=today,
        value=1,
        completed=True,
    )
    log2 = Log(
        id="log-2",
        habit_id=habit.id,
        date=yesterday,
        value=0,
        completed=False,
    )
    storage.logs().create(log1)
    storage.logs().create(log2)

    response = api.get(f"/habits/{habit.id}/logs")
    assert response.status_code == 200
    data = response.json()
    assert data["count"] == 2
    assert len(data["logs"]) == 2


def test_list_logs_nonexistent_habit(api: TestClient):
    response = api.get("/habits/nonexistent-id/logs")
    assert response.status_code == 404

