from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class Log:
    id: str
    habit_id: str
    date: date
    value: int
    completed: bool

