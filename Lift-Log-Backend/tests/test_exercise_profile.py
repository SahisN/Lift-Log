import uuid

import pytest

BASE = "/api/v1/exercise-profile"


def test_create_returns_profile_with_exercise(create_exercise, create_profile):
    exercise_id = create_exercise("Squat")

    response = create_profile(exercise_id)

    assert response.status_code == 201
    body = response.json()
    assert body["current_weight"] == 100
    assert body["achieved_date"] == "2026-01-01"
    assert body["exercise"]["id"] == exercise_id
    assert body["exercise"]["exercise_name"] == "Squat"


def test_create_duplicate_returns_409(create_exercise, create_profile):
    exercise_id = create_exercise()
    assert create_profile(exercise_id).status_code == 201

    assert create_profile(exercise_id).status_code == 409


def test_create_with_unknown_exercise_returns_404(create_profile):
    assert create_profile(str(uuid.uuid4())).status_code == 404


@pytest.mark.parametrize("field", ["user_id", "exercise_id"])
def test_create_with_malformed_id_returns_422(create_exercise, create_profile, field):
    response = create_profile(create_exercise(), **{field: "not-a-uuid"})

    assert response.status_code == 422


@pytest.mark.parametrize(
    ("field", "value"),
    [("current_weight", -1), ("current_reps", 0), ("current_sets", 0)],
)
def test_create_with_impossible_numbers_returns_422(
    create_exercise, create_profile, field, value
):
    response = create_profile(create_exercise(), **{field: value})

    assert response.status_code == 422


def test_get_returns_saved_profile(client, user_id, create_exercise, create_profile):
    created = create_profile(create_exercise()).json()

    response = client.get(f"{BASE}/{created['id']}", params={"user_id": user_id})

    assert response.status_code == 200
    assert response.json() == created


def test_get_another_users_profile_returns_404(client, create_exercise, create_profile):
    created = create_profile(create_exercise()).json()

    response = client.get(
        f"{BASE}/{created['id']}", params={"user_id": str(uuid.uuid4())}
    )

    assert response.status_code == 404


def test_get_with_malformed_id_returns_400(client, user_id):
    response = client.get(f"{BASE}/not-a-uuid", params={"user_id": user_id})

    assert response.status_code == 400


def test_list_is_newest_first_and_paginated(
    client, user_id, create_exercise, create_profile
):
    for name, achieved in [
        ("Oldest", "2026-01-01"),
        ("Newest", "2026-03-01"),
        ("Middle", "2026-02-01"),
    ]:
        response = create_profile(create_exercise(name), achieved_date=achieved)
        assert response.status_code == 201

    def names(page: int) -> list[str]:
        response = client.get(
            f"{BASE}/profiles",
            params={"user_id": user_id, "page": page, "page_size": 2},
        )
        assert response.status_code == 200
        assert response.json()["total_pages"] == 2
        return [item["exercise"]["exercise_name"] for item in response.json()["data"]]

    assert names(1) == ["Newest", "Middle"]
    assert names(2) == ["Oldest"]


def test_list_excludes_other_users(client, create_exercise, create_profile):
    assert create_profile(create_exercise()).status_code == 201

    response = client.get(f"{BASE}/profiles", params={"user_id": str(uuid.uuid4())})

    assert response.status_code == 200
    assert response.json()["data"] == []
