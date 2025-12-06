import pytest
from starlette.testclient import TestClient

from habits.infra.in_memory.storage import InMemory
from habits.runner.app import setup


@pytest.fixture
def storage() -> InMemory:
    return InMemory()


@pytest.fixture
def api(storage: InMemory) -> TestClient:
    return TestClient(setup(storage))

