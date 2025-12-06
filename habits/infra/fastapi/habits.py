from uuid import uuid4

from fastapi import APIRouter, status
from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel

from habits.core.habits import Habit, HabitType
from habits.core.repository import DoesNotExistError
from habits.infra.fastapi.dependency import HabitRepositoryDependency, StorageDependency

habit_api = APIRouter(tags=["Habits"])


class CreateHabitRequest(BaseModel):
    name: str
    description: str
    category: str
    habit_type: HabitType
    target_value: int | None = None
    parent_id: str | None = None


class UpdateHabitRequest(BaseModel):
    name: str | None = None
    description: str | None = None
    category: str | None = None
    habit_type: HabitType | None = None
    target_value: int | None = None
    parent_id: str | None = None


class HabitItem(BaseModel):
    id: str
    name: str
    description: str
    category: str
    habit_type: HabitType
    target_value: int | None
    created_at: str
    parent_id: str | None

    @classmethod
    def from_habit(cls, habit: Habit) -> "HabitItem":
        return cls(
            id=habit.id,
            name=habit.name,
            description=habit.description,
            category=habit.category,
            habit_type=habit.habit_type,
            target_value=habit.target_value,
            created_at=habit.created_at.isoformat(),
            parent_id=habit.parent_id,
        )


class HabitCollection(BaseModel):
    habits: list[HabitItem]
    count: int


@habit_api.post("", status_code=201, response_model=HabitItem)
def create_habit(
    request: CreateHabitRequest,
    repository: HabitRepositoryDependency,
):
    from datetime import date

    habit = Habit(
        id=str(uuid4()),
        name=request.name,
        description=request.description,
        category=request.category,
        habit_type=request.habit_type,
        target_value=request.target_value,
        created_at=date.today(),
        parent_id=request.parent_id,
    )
    repository.create(habit)
    return HabitItem.from_habit(habit)


@habit_api.get("", response_model=HabitCollection)
def list_habits(repository: HabitRepositoryDependency):
    habits = list(repository.read_all())
    return {
        "habits": [HabitItem.from_habit(habit) for habit in habits],
        "count": repository.count(),
    }


@habit_api.get("/{habit_id}", response_model=HabitItem)
def get_habit(habit_id: str, repository: HabitRepositoryDependency):
    try:
        habit = repository.read(habit_id)
        return HabitItem.from_habit(habit)
    except DoesNotExistError:
        return JSONResponse(
            {"detail": f"Habit with id {habit_id} not found"}, 
            status_code=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        return JSONResponse(
            {"detail": f"Error reading habit: {str(e)}"}, 
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@habit_api.put("/{habit_id}", response_model=HabitItem)
def update_habit(
    habit_id: str,
    request: UpdateHabitRequest,
    repository: HabitRepositoryDependency,
):
    try:
        habit = repository.read(habit_id)
        from dataclasses import replace

        updated_habit = replace(
            habit,
            name=request.name if request.name is not None else habit.name,
            description=(
                request.description if request.description is not None else habit.description
            ),
            category=request.category if request.category is not None else habit.category,
            habit_type=(
                request.habit_type if request.habit_type is not None else habit.habit_type
            ),
            target_value=(
                request.target_value
                if request.target_value is not None
                else habit.target_value
            ),
            parent_id=request.parent_id if request.parent_id is not None else habit.parent_id,
        )
        repository.update(updated_habit)
        return HabitItem.from_habit(updated_habit)
    except DoesNotExistError:
        return JSONResponse(
            {"detail": f"Habit with id {habit_id} not found"}, status_code=404
        )


@habit_api.delete("/{habit_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_habit(habit_id: str, repository: HabitRepositoryDependency):
    try:
        repository.delete(habit_id)
        return Response(status_code=status.HTTP_204_NO_CONTENT)
    except DoesNotExistError:
        return JSONResponse(
            {"detail": f"Habit with id {habit_id} not found"}, 
            status_code=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        return JSONResponse(
            {"detail": f"Error deleting habit: {str(e)}"}, 
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@habit_api.get("/{habit_id}/subhabits", response_model=HabitCollection)
def list_subhabits(habit_id: str, storage: StorageDependency):
    try:
        storage.habits().read(habit_id)
    except DoesNotExistError:
        return JSONResponse(
            {"detail": f"Parent habit with id {habit_id} not found"}, status_code=404
        )

    subhabits = list(storage.subhabits_for(habit_id))
    return {
        "habits": [HabitItem.from_habit(habit) for habit in subhabits],
        "count": len(subhabits),
    }


@habit_api.post("/{habit_id}/subhabits", status_code=201, response_model=HabitItem)
def create_subhabit(
    habit_id: str,
    request: CreateHabitRequest,
    repository: HabitRepositoryDependency,
):
    try:
        repository.read(habit_id)  # Validate parent exists
    except DoesNotExistError:
        return JSONResponse(
            {"detail": f"Parent habit with id {habit_id} not found"}, status_code=404
        )

    from datetime import date

    subhabit = Habit(
        id=str(uuid4()),
        name=request.name,
        description=request.description,
        category=request.category,
        habit_type=request.habit_type,
        target_value=request.target_value,
        created_at=date.today(),
        parent_id=habit_id,
    )
    repository.create(subhabit)
    return HabitItem.from_habit(subhabit)

