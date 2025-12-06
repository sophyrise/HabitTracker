from uuid import uuid4

from fastapi import APIRouter
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from habits.core.logs import Log
from habits.core.repository import DoesNotExistError
from habits.infra.fastapi.dependency import (
    HabitRepositoryDependency,
    LogRepositoryDependency,
    StorageDependency,
)

log_api = APIRouter(tags=["Logs"])


class CreateLogRequest(BaseModel):
    date: str
    value: int
    completed: bool


class LogItem(BaseModel):
    id: str
    habit_id: str
    date: str
    value: int
    completed: bool

    @classmethod
    def from_log(cls, log: Log) -> "LogItem":
        return cls(
            id=log.id,
            habit_id=log.habit_id,
            date=log.date.isoformat(),
            value=log.value,
            completed=log.completed,
        )


class LogCollection(BaseModel):
    logs: list[LogItem]
    count: int


@log_api.post("/{habit_id}/logs", status_code=201, response_model=LogItem)
def create_log(
    habit_id: str,
    request: CreateLogRequest,
    habits: HabitRepositoryDependency,
    logs: LogRepositoryDependency,
):
    try:
        habits.read(habit_id)  # Validate habit exists
    except DoesNotExistError:
        return JSONResponse(
            {"detail": f"Habit with id {habit_id} not found"}, status_code=404
        )

    from datetime import date

    log = Log(
        id=str(uuid4()),
        habit_id=habit_id,
        date=date.fromisoformat(request.date),
        value=request.value,
        completed=request.completed,
    )
    logs.create(log)
    return LogItem.from_log(log)


@log_api.get("/{habit_id}/logs", response_model=LogCollection)
def list_logs(habit_id: str, storage: StorageDependency):
    try:
        storage.habits().read(habit_id)
    except DoesNotExistError:
        return JSONResponse(
            {"detail": f"Habit with id {habit_id} not found"}, status_code=404
        )

    log_list = list(storage.logs_for(habit_id))
    return {
        "logs": [LogItem.from_log(log) for log in log_list],
        "count": len(log_list),
    }

