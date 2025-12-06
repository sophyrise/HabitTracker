from __future__ import annotations

from typing import Protocol, Iterable

import uvicorn
from fastapi import FastAPI

from habits.core.habits import Habit
from habits.core.logs import Log
from habits.core.repository import Repository
from habits.infra.fastapi.habits import habit_api
from habits.infra.fastapi.logs import log_api
from habits.infra.fastapi.stats import stats_api
from habits.infra.sqlite.storage import Sqlite


def setup(storage: Storage) -> FastAPI:
    app = FastAPI(
        title="Smart Habit Tracker API",
        description="A RESTful backend service for tracking daily habits, progress, and statistics",
        version="0.1.0",
    )
    app.state.storage = storage
    app.state.habits = storage.habits()
    app.state.logs = storage.logs()
    
    app.include_router(habit_api, prefix="/habits")
    app.include_router(log_api, prefix="/habits")
    app.include_router(stats_api, prefix="/habits")
    return app


class Storage(Protocol):
    def habits(self) -> Repository[Habit]:
        pass

    def logs(self) -> Repository[Log]:
        pass

    def logs_for(self, habit_id: str) -> Iterable[Log]:
        pass

    def subhabits_for(self, parent_id: str) -> Iterable[Habit]:
        pass


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("🚀 Starting Habit Tracker API Server...")
    print("=" * 60)
    print("\n📚 Access the API at:")
    print("   Swagger UI: http://localhost:8000/docs")
    print("\n" + "=" * 60 + "\n")
    uvicorn.run(setup(Sqlite("habits.db").setup()), host="127.0.0.1", port=8000, log_level="info")

