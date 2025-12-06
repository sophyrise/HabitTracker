import sqlite3
from dataclasses import dataclass
from datetime import date
from typing import Iterable

from habits.core.logs import Log
from habits.core.repository import DoesNotExistError


@dataclass
class LogSqliteRepository:
    dsn: str

    def setup(self) -> None:
        with sqlite3.connect(self.dsn) as connection:
            cursor = connection.cursor()
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS logs
                (
                    id        TEXT PRIMARY KEY,
                    habit_id  TEXT NOT NULL,
                    date      TEXT NOT NULL,
                    value     INTEGER NOT NULL,
                    completed BOOLEAN NOT NULL
                )
                """
            )

    def create(self, item: Log) -> None:
        with sqlite3.connect(self.dsn) as connection:
            cursor = connection.cursor()
            cursor.execute(
                """
                INSERT INTO logs (id, habit_id, date, value, completed)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    item.id,
                    item.habit_id,
                    item.date.isoformat(),
                    item.value,
                    item.completed,
                ),
            )

    def read(self, item_id: str) -> Log:
        with sqlite3.connect(self.dsn) as connection:
            connection.row_factory = sqlite3.Row
            row = connection.execute(
                """
                SELECT * FROM logs WHERE id = ?
                """,
                (item_id,),
            ).fetchone()

            if row is None:
                raise DoesNotExistError(item_id)

            return Log(
                id=row["id"],
                habit_id=row["habit_id"],
                date=date.fromisoformat(row["date"]),
                value=row["value"],
                completed=bool(row["completed"]),
            )

    def delete(self, item_id: str) -> None:
        connection = sqlite3.connect(self.dsn)
        try:
            cursor = connection.cursor()
            cursor.execute(
                "DELETE FROM logs WHERE id = ?",
                (item_id,),
            )
            if cursor.rowcount == 0:
                raise DoesNotExistError(item_id)
            connection.commit()
        finally:
            connection.close()

    def update(self, item: Log) -> None:
        with sqlite3.connect(self.dsn) as connection:
            cursor = connection.cursor()
            cursor.execute(
                """
                UPDATE logs
                SET habit_id = ?, date = ?, value = ?, completed = ?
                WHERE id = ?
                """,
                (
                    item.habit_id,
                    item.date.isoformat(),
                    item.value,
                    item.completed,
                    item.id,
                ),
            )
            if cursor.rowcount == 0:
                raise DoesNotExistError(item.id)

    def read_all(self) -> Iterable[Log]:
        with sqlite3.connect(self.dsn) as connection:
            connection.row_factory = sqlite3.Row
            cursor = connection.cursor()
            cursor.execute("SELECT * FROM logs;")
            items = cursor.fetchall()

        return [
            Log(
                id=row["id"],
                habit_id=row["habit_id"],
                date=date.fromisoformat(row["date"]),
                value=row["value"],
                completed=bool(row["completed"]),
            )
            for row in items
        ]

    def count(self) -> int:
        with sqlite3.connect(self.dsn) as connection:
            cursor = connection.cursor()
            cursor.execute("SELECT COUNT(*) FROM logs;")
            result = cursor.fetchone()
            return int(result[0]) if result else 0

    def clear(self) -> None:
        with sqlite3.connect(self.dsn) as connection:
            cursor = connection.cursor()
            cursor.execute("DELETE FROM logs;")

