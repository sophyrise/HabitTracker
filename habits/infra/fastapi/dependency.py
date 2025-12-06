from typing import Annotated, Protocol, cast

from fastapi import Depends
from fastapi.requests import Request

from habits.core.habits import Habit
from habits.core.logs import Log
from habits.core.repository import Repository


def _habits(request: Request) -> Repository[Habit]:
    return cast(Repository[Habit], request.app.state.habits)


HabitRepositoryDependency = Annotated[Repository[Habit], Depends(_habits)]


def _logs(request: Request) -> Repository[Log]:
    return cast(Repository[Log], request.app.state.logs)


LogRepositoryDependency = Annotated[Repository[Log], Depends(_logs)]


class StorageProtocol(Protocol):
    def habits(self) -> Repository[Habit]:
        ...

    def logs(self) -> Repository[Log]:
        ...

    def logs_for(self, habit_id: str):
        ...

    def subhabits_for(self, parent_id: str):
        ...


def _storage(request: Request) -> StorageProtocol:
    return cast(StorageProtocol, request.app.state.storage)


StorageDependency = Annotated[StorageProtocol, Depends(_storage)]

