from typing import Annotated, cast

from fastapi import Depends
from fastapi.requests import Request

from habits.core.habits import Habit
from habits.core.logs import Log
from habits.core.repository import Repository
from habits.infra.in_memory.storage import InMemory


def _habits(request: Request) -> Repository[Habit]:
    return cast(Repository[Habit], request.app.state.habits)


HabitRepositoryDependency = Annotated[Repository[Habit], Depends(_habits)]


def _logs(request: Request) -> Repository[Log]:
    return cast(Repository[Log], request.app.state.logs)


LogRepositoryDependency = Annotated[Repository[Log], Depends(_logs)]


def _storage(request: Request) -> InMemory:
    return cast(InMemory, request.app.state.storage)


StorageDependency = Annotated[InMemory, Depends(_storage)]

