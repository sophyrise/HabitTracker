from datetime import date

import pytest

from habits.core.habits import Habit, HabitType
from habits.core.repository import DoesNotExistError
from habits.infra.in_memory.repository import InMemoryRepository


@pytest.fixture
def repository() -> InMemoryRepository[Habit]:
    return InMemoryRepository[Habit]()


def test_create_and_read(repository: InMemoryRepository[Habit]):
    habit = Habit(
        id="1",
        name="Test Habit",
        description="Test Description",
        category="Health",
        habit_type=HabitType.BOOLEAN,
        target_value=None,
        created_at=date.today(),
    )
    repository.create(habit)
    assert repository.read("1") == habit


def test_read_nonexistent(repository: InMemoryRepository[Habit]):
    with pytest.raises(DoesNotExistError):
        repository.read("nonexistent")


def test_update(repository: InMemoryRepository[Habit]):
    habit = Habit(
        id="1",
        name="Test Habit",
        description="Test Description",
        category="Health",
        habit_type=HabitType.BOOLEAN,
        target_value=None,
        created_at=date.today(),
    )
    repository.create(habit)

    updated = Habit(
        id="1",
        name="Updated Habit",
        description="Updated Description",
        category="Health",
        habit_type=HabitType.BOOLEAN,
        target_value=None,
        created_at=date.today(),
    )
    repository.update(updated)
    assert repository.read("1").name == "Updated Habit"


def test_delete(repository: InMemoryRepository[Habit]):
    habit = Habit(
        id="1",
        name="Test Habit",
        description="Test Description",
        category="Health",
        habit_type=HabitType.BOOLEAN,
        target_value=None,
        created_at=date.today(),
    )
    repository.create(habit)
    repository.delete("1")

    with pytest.raises(DoesNotExistError):
        repository.read("1")


def test_read_all(repository: InMemoryRepository[Habit]):
    habit1 = Habit(
        id="1",
        name="Habit 1",
        description="Description 1",
        category="Health",
        habit_type=HabitType.BOOLEAN,
        target_value=None,
        created_at=date.today(),
    )
    habit2 = Habit(
        id="2",
        name="Habit 2",
        description="Description 2",
        category="Learning",
        habit_type=HabitType.NUMERIC,
        target_value=10,
        created_at=date.today(),
    )
    repository.create(habit1)
    repository.create(habit2)

    all_habits = repository.read_all()
    assert len(all_habits) == 2
    assert repository.count() == 2

