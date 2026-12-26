import os

# Blank these before the app is imported so tests always use a throwaway
# testcontainer, never the database configured in .env.
os.environ["ASYNC_DATABASE_URL"] = ""
os.environ["DATABASE_URL"] = ""

import uuid

import pytest
from fastapi.testclient import TestClient
from server import app


@pytest.fixture(scope="session")
def client():
    with TestClient(app, raise_server_exceptions=False) as test_client:
        yield test_client


@pytest.fixture
def user_id() -> str:
    """A fresh user per test, so tests don't see each other's profiles."""
    return str(uuid.uuid4())


@pytest.fixture
def create_exercise(client):
    def _create(name: str = "Bench Press") -> str:
        response = client.post(
            "/api/v1/exercise/create",
            json={
                "exercise_name": name,
                "muscle_group": ["chest"],
                "category": "barbell",
                "is_custom": False,
            },
        )
        assert response.status_code == 201
        return response.json()["id"]

    return _create


@pytest.fixture
def create_profile(client, user_id):
    def _create(exercise_id: str, /, **overrides):
        payload = {
            "user_id": user_id,
            "exercise_id": exercise_id,
            "current_weight": 100,
            "current_reps": 5,
            "current_sets": 3,
            "achieved_date": "2026-01-01",
        }
        return client.post("/api/v1/exercise-profile/create", json=payload | overrides)

    return _create
