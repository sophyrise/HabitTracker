import sqlite3
from dataclasses import dataclass
from datetime import date
from typing import Iterable

from habits.core.habits import Habit, HabitType
from habits.core.repository import DoesNotExistError


@dataclass
class HabitSqliteRepository:
    dsn: str

    def setup(self) -> None:
        with sqlite3.connect(self.dsn) as connection:
            cursor = connection.cursor()
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS habits
                (
                    id          TEXT PRIMARY KEY,
                    name        TEXT NOT NULL,
                    description TEXT NOT NULL,
                    category    TEXT NOT NULL,
                    habit_type  TEXT NOT NULL,
                    target_value INTEGER,
                    created_at  TEXT NOT NULL,
                    parent_id   TEXT
                )
                """
            )

    def create(self, item: Habit) -> None:
        with sqlite3.connect(self.dsn) as connection:
            cursor = connection.cursor()
            cursor.execute(
                """
                INSERT INTO habits (id, name, description, category, habit_type, target_value, created_at, parent_id)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    item.id,
                    item.name,
                    item.description,
                    item.category,
                    item.habit_type.value,
                    item.target_value,
                    item.created_at.isoformat(),
                    item.parent_id,
                ),
            )

    def read(self, item_id: str) -> Habit:
        with sqlite3.connect(self.dsn) as connection:
            connection.row_factory = sqlite3.Row
            row = connection.execute(
                """
                SELECT * FROM habits WHERE id = ?
                """,
                (item_id,),
            ).fetchone()

            if row is None:
                raise DoesNotExistError(item_id)

            return Habit(
                id=row["id"],
                name=row["name"],
                description=row["description"],
                category=row["category"],
                habit_type=HabitType(row["habit_type"]),
                target_value=row["target_value"],
                created_at=date.fromisoformat(row["created_at"]),
                parent_id=row["parent_id"],
            )

    def delete(self, item_id: str) -> None:
        connection = sqlite3.connect(self.dsn)
        try:
            cursor = connection.cursor()
            cursor.execute(
                "DELETE FROM habits WHERE id = ?",
                (item_id,),
            )
            if cursor.rowcount == 0:
                raise DoesNotExistError(item_id)
            connection.commit()
        except DoesNotExistError:
            connection.rollback()
            raise
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def update(self, item: Habit) -> None:
        with sqlite3.connect(self.dsn) as connection:
            cursor = connection.cursor()
            cursor.execute(
                """
                UPDATE habits
                SET name = ?, description = ?, category = ?, habit_type = ?, target_value = ?, parent_id = ?
                WHERE id = ?
                """,
                (
                    item.name,
                    item.description,
                    item.category,
                    item.habit_type.value,
                    item.target_value,
                    item.parent_id,
                    item.id,
                ),
            )
            if cursor.rowcount == 0:
                raise DoesNotExistError(item.id)

    def read_all(self) -> Iterable[Habit]:
        with sqlite3.connect(self.dsn) as connection:
            connection.row_factory = sqlite3.Row
            cursor = connection.cursor()
            cursor.execute("SELECT * FROM habits;")
            items = cursor.fetchall()

        return [
            Habit(
                id=row["id"],
                name=row["name"],
                description=row["description"],
                category=row["category"],
                habit_type=HabitType(row["habit_type"]),
                target_value=row["target_value"],
                created_at=date.fromisoformat(row["created_at"]),
                parent_id=row["parent_id"],
            )
            for row in items
        ]

    def count(self) -> int:
        with sqlite3.connect(self.dsn) as connection:
            cursor = connection.cursor()
            cursor.execute("SELECT COUNT(*) FROM habits;")
            result = cursor.fetchone()
            return int(result[0]) if result else 0

    def clear(self) -> None:
        with sqlite3.connect(self.dsn) as connection:
            cursor = connection.cursor()
            cursor.execute("DELETE FROM habits;")

