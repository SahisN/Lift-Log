import uuid

import pytest

BASE = "/api/v1/exercise-log"


@pytest.fixture
def profile_id(create_exercise, create_profile) -> str:
    """A profile starting at 100 kg, 5 reps, 3 sets on 2026-01-01."""
    response = create_profile(create_exercise())
    assert response.status_code == 201
    return response.json()["id"]


@pytest.fixture
def create_log(client, user_id, profile_id):
    def _create(**overrides):
        payload = {
            "user_id": user_id,
            "profile_id": profile_id,
            "weight": 105,
            "reps": 6,
            "sets": 4,
            "date": "2026-01-08",
        }
        return client.post(f"{BASE}/create", json=payload | overrides)

    return _create


@pytest.fixture
def list_logs(client, user_id, profile_id):
    def _list(**overrides):
        params = {
            "user_id": user_id,
            "profile_id": profile_id,
            "start_date": "2026-01-01",
            "end_date": "2026-01-31",
        }
        return client.get(f"{BASE}/logs", params=params | overrides)

    return _list


@pytest.fixture
def update_log(client, user_id):
    def _update(log_id: str, /, **changes):
        payload = {"user_id": user_id, "log_id": log_id}
        return client.patch(f"{BASE}/update", json=payload | changes)

    return _update


@pytest.fixture
def delete_log(client, user_id):
    def _delete(log_id: str, /, **overrides):
        payload = {"user_id": user_id, "log_id": log_id}
        return client.post(f"{BASE}/delete", json=payload | overrides)

    return _delete


@pytest.fixture
def current(client, user_id, profile_id):
    """The numbers the profile shows now, as (weight, reps, sets, date)."""

    def _current():
        body = client.get(
            f"/api/v1/exercise-profile/{profile_id}", params={"user_id": user_id}
        ).json()
        return (
            body["current_weight"],
            body["current_reps"],
            body["current_sets"],
            body["achieved_date"],
        )

    return _current


def points(response) -> list[tuple[str, float]]:
    assert response.status_code == 200
    return [(log["date"], log["weight"]) for log in response.json()["data"]]


def test_create_returns_saved_log(create_log, profile_id):
    response = create_log()

    assert response.status_code == 201
    body = response.json()
    assert uuid.UUID(body.pop("id"))
    assert body == {
        "profile_id": profile_id,
        "date": "2026-01-08",
        "weight": 105,
        "reps": 6,
        "sets": 4,
    }


def test_new_profile_starts_with_one_log(list_logs):
    assert points(list_logs()) == [("2026-01-01", 100)]


def test_profile_follows_latest_workout_even_if_lighter(create_log, current):
    create_log(weight=105, date="2026-01-08")
    assert current() == (105, 6, 4, "2026-01-08")

    create_log(weight=90, date="2026-01-15")
    assert current() == (90, 6, 4, "2026-01-15")


def test_second_log_on_same_day_updates_profile(create_log, current):
    create_log(weight=105)
    create_log(weight=95)

    assert current() == (95, 6, 4, "2026-01-08")


def test_late_log_is_saved_but_leaves_profile_alone(create_log, list_logs, current):
    create_log(weight=90, date="2026-01-15")
    assert create_log(weight=105, date="2026-01-08").status_code == 201

    assert current() == (90, 6, 4, "2026-01-15")
    assert points(list_logs()) == [
        ("2026-01-01", 100),
        ("2026-01-08", 105),
        ("2026-01-15", 90),
    ]


def test_list_includes_both_end_dates_and_nothing_outside(create_log, list_logs):
    for day in ("2026-01-07", "2026-01-08", "2026-01-15", "2026-01-16"):
        create_log(date=day)

    response = list_logs(start_date="2026-01-08", end_date="2026-01-15")

    assert points(response) == [("2026-01-08", 105), ("2026-01-15", 105)]


def test_list_with_no_workouts_in_range_is_empty(list_logs):
    assert points(list_logs(start_date="2025-01-01", end_date="2025-01-31")) == []


def test_list_excludes_the_users_other_profiles(
    create_exercise, create_profile, create_log, list_logs
):
    other = create_profile(create_exercise("Squat")).json()["id"]
    create_log(profile_id=other, weight=200)

    assert points(list_logs()) == [("2026-01-01", 100)]


@pytest.mark.parametrize("field", ["user_id", "profile_id"])
def test_unknown_profile_or_wrong_user_returns_404(
    create_log, list_logs, current, field
):
    someone_else = {field: str(uuid.uuid4())}

    assert create_log(**someone_else).status_code == 404
    assert list_logs(**someone_else).status_code == 404
    assert current() == (100, 5, 3, "2026-01-01")
    assert points(list_logs()) == [("2026-01-01", 100)]


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("weight", -1),
        ("reps", 0),
        ("sets", 0),
        ("date", "not-a-date"),
        ("profile_id", "not-a-uuid"),
    ],
)
def test_create_with_invalid_data_returns_422(create_log, field, value):
    assert create_log(**{field: value}).status_code == 422


def test_bodyweight_exercise_can_be_logged_with_zero_weight(create_log):
    assert create_log(weight=0).status_code == 201


def test_list_with_reversed_dates_returns_422(list_logs):
    response = list_logs(start_date="2026-01-31", end_date="2026-01-01")

    assert response.status_code == 422


def test_list_without_dates_returns_422(client, user_id, profile_id):
    response = client.get(
        f"{BASE}/logs", params={"user_id": user_id, "profile_id": profile_id}
    )

    assert response.status_code == 422


def test_list_with_malformed_id_returns_400(list_logs):
    assert list_logs(profile_id="not-a-uuid").status_code == 400


def test_logs_on_same_day_are_listed_in_the_order_they_were_created(
    create_log, list_logs
):
    weights = [105, 95, 110, 90, 100]
    for weight in weights:
        create_log(weight=weight)

    assert [weight for _, weight in points(list_logs())[1:]] == weights


def test_update_changes_only_the_given_fields(create_log, update_log, list_logs):
    log = create_log().json()

    response = update_log(log["id"], weight=90)

    assert response.status_code == 200
    assert response.json() == log | {"weight": 90}
    assert list_logs().json()["data"][-1] == log | {"weight": 90}


def test_update_can_change_every_field(create_log, update_log, profile_id):
    log = create_log().json()
    changes = {"weight": 80, "reps": 10, "sets": 2, "date": "2026-01-10"}

    response = update_log(log["id"], **changes)

    assert response.json() == {"id": log["id"], "profile_id": profile_id} | changes


def test_updating_latest_log_updates_profile(create_log, update_log, current):
    log = create_log(weight=900).json()

    update_log(log["id"], weight=90)

    assert current() == (90, 6, 4, "2026-01-08")


def test_updating_older_log_leaves_profile_alone(create_log, update_log, current):
    older = create_log(date="2026-01-08").json()
    create_log(weight=90, date="2026-01-15")

    update_log(older["id"], weight=200)

    assert current() == (90, 6, 4, "2026-01-15")


def test_moving_latest_log_back_shows_the_new_latest(create_log, update_log, current):
    create_log(weight=105, date="2026-01-08")
    wrong_date = create_log(weight=90, date="2036-01-15").json()

    update_log(wrong_date["id"], date="2026-01-05")

    assert current() == (105, 6, 4, "2026-01-08")


def test_deleting_latest_log_falls_back_to_previous(
    create_log, delete_log, list_logs, current
):
    create_log(weight=105, date="2026-01-08")
    typo = create_log(weight=900, date="2026-01-15").json()

    response = delete_log(typo["id"])

    assert response.status_code == 204
    assert current() == (105, 6, 4, "2026-01-08")
    assert points(list_logs()) == [("2026-01-01", 100), ("2026-01-08", 105)]


def test_deleting_one_of_several_same_day_logs_shows_the_last_remaining(
    create_log, delete_log, current
):
    create_log(weight=105)
    create_log(weight=95)
    last = create_log(weight=110).json()

    delete_log(last["id"])

    assert current() == (95, 6, 4, "2026-01-08")


def test_deleting_the_only_log_returns_409(delete_log, list_logs):
    only = list_logs().json()["data"][0]

    assert delete_log(only["id"]).status_code == 409
    assert points(list_logs()) == [("2026-01-01", 100)]


@pytest.mark.parametrize("field", ["user_id", "log_id"])
def test_changing_unknown_log_or_another_users_log_returns_404(
    client, user_id, create_log, list_logs, field
):
    log = create_log().json()
    payload = {"user_id": user_id, "log_id": log["id"]} | {field: str(uuid.uuid4())}

    updated = client.patch(f"{BASE}/update", json=payload | {"weight": 1})
    deleted = client.post(f"{BASE}/delete", json=payload)

    assert (updated.status_code, deleted.status_code) == (404, 404)
    assert list_logs().json()["data"][-1] == log


@pytest.mark.parametrize(
    ("field", "value"),
    [("weight", -1), ("reps", 0), ("sets", 0), ("date", "not-a-date")],
)
def test_update_with_invalid_data_returns_422(create_log, update_log, field, value):
    log = create_log().json()

    assert update_log(log["id"], **{field: value}).status_code == 422
