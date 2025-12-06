from dataclasses import dataclass, field
from typing import Iterable

from habits.core.habits import Habit
from habits.core.logs import Log
from habits.core.repository import Repository
from habits.infra.in_memory.repository import FilteredRepository
from habits.infra.sqlite.habits import HabitSqliteRepository
from habits.infra.sqlite.logs import LogSqliteRepository


@dataclass
class Sqlite:
    dsn: str

    _habits: Repository[Habit] = field(init=False)
    _logs: Repository[Log] = field(init=False)

    def __post_init__(self) -> None:
        self._habits = HabitSqliteRepository(self.dsn)
        self._logs = LogSqliteRepository(self.dsn)

    def setup(self) -> "Sqlite":
        HabitSqliteRepository(self.dsn).setup()
        LogSqliteRepository(self.dsn).setup()
        return self

    def habits(self) -> Repository[Habit]:
        return self._habits

    def logs(self) -> Repository[Log]:
        return self._logs

    def logs_for(self, habit_id: str) -> Iterable[Log]:
        return FilteredRepository(
            self.logs(),
            key="habit_id",
            value=habit_id,
        )

    def subhabits_for(self, parent_id: str) -> Iterable[Habit]:
        return FilteredRepository(
            self.habits(),
            key="parent_id",
            value=parent_id,
        )

