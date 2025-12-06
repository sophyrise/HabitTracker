from copy import deepcopy
from dataclasses import dataclass, field
from typing import Any, Iterator

from habits.core.repository import DoesNotExistError, Repository


@dataclass
class InMemoryRepository[T]:
    items: dict[str, T] = field(default_factory=dict)

    def create(self, item: T) -> None:
        self.items[getattr(item, "id")] = item

    def read(self, item_id: str) -> T:
        try:
            return deepcopy(self.items[item_id])
        except KeyError:
            raise DoesNotExistError(item_id)

    def delete(self, item_id: str) -> None:
        try:
            del self.items[item_id]
        except KeyError:
            raise DoesNotExistError(item_id)

    def update(self, item: T) -> None:
        if getattr(item, "id") not in self.items:
            raise DoesNotExistError(getattr(item, "id"))
        self.items[getattr(item, "id")] = item

    def read_all(self) -> list[T]:
        return list(self.items.values())

    def count(self) -> int:
        return len(self.items)


@dataclass
class FilteredRepository[T]:
    inner: Repository[T]
    key: str
    value: Any

    def __iter__(self) -> Iterator[T]:
        return iter(
            [
                item
                for item in self.inner.read_all()
                if getattr(item, self.key) == self.value
            ]
        )

