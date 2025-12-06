from fastapi import APIRouter
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from habits.core.repository import DoesNotExistError
from habits.core.statistics import Statistics
from habits.core.statistics_calculator import DefaultStatisticsCalculator
from habits.infra.fastapi.dependency import StorageDependency

stats_api = APIRouter(tags=["Statistics"])


class StatisticsResponse(BaseModel):
    total_completions: int
    current_streak: int
    longest_streak: int
    average_value: float
    completion_rate: float

    @classmethod
    def from_statistics(cls, stats: Statistics) -> "StatisticsResponse":
        return cls(
            total_completions=stats.total_completions,
            current_streak=stats.current_streak,
            longest_streak=stats.longest_streak,
            average_value=stats.average_value,
            completion_rate=stats.completion_rate,
        )


@stats_api.get("/{habit_id}/stats", response_model=StatisticsResponse)
def get_statistics(habit_id: str, storage: StorageDependency):
    try:
        storage.habits().read(habit_id)
    except DoesNotExistError:
        return JSONResponse(
            {"detail": f"Habit with id {habit_id} not found"}, status_code=404
        )

    logs = storage.logs_for(habit_id)
    calculator = DefaultStatisticsCalculator()
    statistics = calculator.calculate(logs)
    return StatisticsResponse.from_statistics(statistics)

