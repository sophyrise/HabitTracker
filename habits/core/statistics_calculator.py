from datetime import date, timedelta
from typing import Iterable

from habits.core.logs import Log
from habits.core.statistics import Statistics


class DefaultStatisticsCalculator:
    def calculate(self, logs: Iterable[Log]) -> Statistics:
        log_list = list(logs)
        
        if not log_list:
            return Statistics(
                total_completions=0,
                current_streak=0,
                longest_streak=0,
                average_value=0.0,
                completion_rate=0.0,
            )

        sorted_logs = sorted(log_list, key=lambda log: log.date, reverse=True)
        
        total_completions = sum(1 for log in log_list if log.completed)
        total_value = sum(log.value for log in log_list)
        average_value = total_value / len(log_list) if log_list else 0.0
        
        completion_rate = (
            total_completions / len(log_list) * 100.0 if log_list else 0.0
        )

        current_streak = self._calculate_current_streak(sorted_logs)
        longest_streak = self._calculate_longest_streak(sorted_logs)

        return Statistics(
            total_completions=total_completions,
            current_streak=current_streak,
            longest_streak=longest_streak,
            average_value=average_value,
            completion_rate=completion_rate,
        )

    def _calculate_current_streak(self, sorted_logs: list[Log]) -> int:
        if not sorted_logs:
            return 0

        streak = 0
        expected_date = date.today()
        
        for log in sorted_logs:
            # Skip future dates
            if log.date > expected_date:
                continue
            # If we've passed the expected date, streak is broken
            if log.date < expected_date:
                break
            # If date matches expected date
            if log.date == expected_date:
                if log.completed:
                    streak += 1
                    expected_date = log.date - timedelta(days=1)
                else:
                    # Streak broken
                    break

        return streak

    def _calculate_longest_streak(self, sorted_logs: list[Log]) -> int:
        if not sorted_logs:
            return 0

        longest = 0
        current = 0
        prev_date = None

        for log in sorted_logs:
            if log.completed:
                if prev_date is None or (prev_date - log.date).days == 1:
                    current += 1
                else:
                    longest = max(longest, current)
                    current = 1
                prev_date = log.date
            else:
                longest = max(longest, current)
                current = 0
                prev_date = None

        return max(longest, current)

