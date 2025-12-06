from dataclasses import dataclass
from typing import Protocol, Iterable

from habits.core.logs import Log


@dataclass
class Statistics:
    total_completions: int
    current_streak: int
    longest_streak: int
    average_value: float
    completion_rate: float


class StatisticsCalculator(Protocol):
    def calculate(self, logs: Iterable[Log]) -> Statistics:
        pass

