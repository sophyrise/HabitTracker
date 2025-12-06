from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient

from habits.core.habits import Habit, HabitType
from habits.core.logs import Log
from habits.infra.in_memory.storage import InMemory


@pytest.fixture
def habit(api: TestClient, storage: InMemory):
    habit = Habit(
        id="test-habit-1",
        name="Exercise",
        description="Exercise daily",
        category="Health",
        habit_type=HabitType.BOOLEAN,
        target_value=None,
        created_at=date.today(),
    )
    storage.habits().create(habit)
    return habit


def test_get_statistics_empty(api: TestClient, habit: Habit):
    response = api.get(f"/habits/{habit.id}/stats")
    assert response.status_code == 200
    data = response.json()
    assert data["total_completions"] == 0
    assert data["current_streak"] == 0
    assert data["longest_streak"] == 0
    assert data["average_value"] == 0.0
    assert data["completion_rate"] == 0.0


def test_get_statistics_with_logs(api: TestClient, storage: InMemory, habit: Habit):
    today = date.today()
    yesterday = today - timedelta(days=1)
    two_days_ago = today - timedelta(days=2)

    storage.logs().create(
        Log(
            id="log-1",
            habit_id=habit.id,
            date=today,
            value=1,
            completed=True,
        )
    )
    storage.logs().create(
        Log(
            id="log-2",
            habit_id=habit.id,
            date=yesterday,
            value=1,
            completed=True,
        )
    )
    storage.logs().create(
        Log(
            id="log-3",
            habit_id=habit.id,
            date=two_days_ago,
            value=0,
            completed=False,
        )
    )

    response = api.get(f"/habits/{habit.id}/stats")
    assert response.status_code == 200
    data = response.json()
    assert data["total_completions"] == 2
    assert data["current_streak"] >= 1
    assert data["completion_rate"] > 0


def test_get_statistics_nonexistent_habit(api: TestClient):
    response = api.get("/habits/nonexistent-id/stats")
    assert response.status_code == 404

