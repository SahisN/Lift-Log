from sqlalchemy.ext.asyncio import AsyncSession


def test_failed_commit_is_not_reported_as_success(client, monkeypatch):
    """The commit must run before the response is sent, not after it."""

    async def failing_commit(self):
        raise RuntimeError("commit failed")

    monkeypatch.setattr(AsyncSession, "commit", failing_commit)

    response = client.post(
        "/api/v1/exercise/create",
        json={
            "exercise_name": "Bench Press",
            "muscle_group": ["chest"],
            "category": "barbell",
            "is_custom": False,
        },
    )

    assert response.status_code == 500
