from datetime import date, timedelta

import pytest

from habits.core.logs import Log
from habits.core.statistics_calculator import DefaultStatisticsCalculator


def test_empty_statistics():
    calculator = DefaultStatisticsCalculator()
    stats = calculator.calculate([])
    assert stats.total_completions == 0
    assert stats.current_streak == 0
    assert stats.longest_streak == 0
    assert stats.average_value == 0.0
    assert stats.completion_rate == 0.0


def test_statistics_with_completions():
    today = date.today()
    logs = [
        Log(id="1", habit_id="h1", date=today, value=1, completed=True),
        Log(
            id="2",
            habit_id="h1",
            date=today - timedelta(days=1),
            value=1,
            completed=True,
        ),
        Log(
            id="3",
            habit_id="h1",
            date=today - timedelta(days=2),
            value=0,
            completed=False,
        ),
    ]

    calculator = DefaultStatisticsCalculator()
    stats = calculator.calculate(logs)

    assert stats.total_completions == 2
    assert stats.completion_rate == pytest.approx(66.67, abs=0.01)
    assert stats.average_value == pytest.approx(0.67, abs=0.01)


def test_current_streak():
    today = date.today()
    logs = [
        Log(id="1", habit_id="h1", date=today, value=1, completed=True),
        Log(
            id="2",
            habit_id="h1",
            date=today - timedelta(days=1),
            value=1,
            completed=True,
        ),
        Log(
            id="3",
            habit_id="h1",
            date=today - timedelta(days=2),
            value=1,
            completed=True,
        ),
    ]

    calculator = DefaultStatisticsCalculator()
    stats = calculator.calculate(logs)

    assert stats.current_streak >= 3


def test_longest_streak():
    today = date.today()
    logs = [
        Log(id="1", habit_id="h1", date=today, value=1, completed=True),
        Log(
            id="2",
            habit_id="h1",
            date=today - timedelta(days=1),
            value=1,
            completed=True,
        ),
        Log(
            id="3",
            habit_id="h1",
            date=today - timedelta(days=2),
            value=0,
            completed=False,
        ),
        Log(
            id="4",
            habit_id="h1",
            date=today - timedelta(days=3),
            value=1,
            completed=True,
        ),
        Log(
            id="5",
            habit_id="h1",
            date=today - timedelta(days=4),
            value=1,
            completed=True,
        ),
    ]

    calculator = DefaultStatisticsCalculator()
    stats = calculator.calculate(logs)

    assert stats.longest_streak >= 2

