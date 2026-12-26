import pytest

API = "/api/v1"


@pytest.fixture(scope="module")
def spec(client) -> dict:
    return client.get("/openapi.json").json()


def test_every_endpoint_and_group_has_a_description(spec):
    described = {tag["name"] for tag in spec["tags"] if tag["description"]}

    for path, methods in spec["paths"].items():
        if not path.startswith(API):
            continue
        for method, operation in methods.items():
            assert operation.get("description"), f"{method} {path}"
            assert set(operation["tags"]) <= described, f"{method} {path}"


@pytest.mark.parametrize(
    ("method", "path", "errors"),
    [
        ("get", "/exercise/{exercise_id}", {"400", "404"}),
        ("get", "/exercise-profile/profiles", {"400"}),
        ("get", "/exercise-profile/{profile_id}", {"400", "404"}),
        ("post", "/exercise-profile/create", {"404", "409"}),
        ("get", "/exercise-log/logs", {"400", "404"}),
        ("post", "/exercise-log/create", {"404"}),
        ("patch", "/exercise-log/update", {"404"}),
        ("post", "/exercise-log/delete", {"404", "409"}),
    ],
)
def test_endpoint_documents_its_errors(spec, method, path, errors):
    responses = set(spec["paths"][API + path][method]["responses"])

    # FastAPI adds 422 itself.
    assert {code for code in responses if code >= "400"} == errors | {"422"}
