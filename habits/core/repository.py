from typing import TypeVar, Protocol, Iterable

T = TypeVar("T")


class Repository(Protocol[T]):
    def create(self, item: T) -> None:
        pass

    def read(self, item_id: str) -> T:
        pass

    def delete(self, item_id: str) -> None:
        pass

    def update(self, item: T) -> None:
        pass

    def read_all(self) -> Iterable[T]:
        pass

    def count(self) -> int:
        pass


class DoesNotExistError(Exception):
    def __init__(self, item_id: str):
        self.item_id = item_id
        super().__init__(f"Item with id {item_id} does not exist")

