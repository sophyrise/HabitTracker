from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from enum import Enum
from typing import Optional


class HabitType(str, Enum):
    BOOLEAN = "boolean"
    NUMERIC = "numeric"


@dataclass(frozen=True)
class Habit:
    id: str
    name: str
    description: str
    category: str
    habit_type: HabitType
    target_value: Optional[int]
    created_at: date
    parent_id: Optional[str] = None

