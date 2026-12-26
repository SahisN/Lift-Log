from fastapi import APIRouter

base_router = APIRouter()
sys_router = APIRouter(tags=["SYS"])
api_router = APIRouter(prefix="/api/v1")

exercise_router = APIRouter(prefix="/exercise", tags=["EXERCISE"])
exercise_profile_router = APIRouter(
    prefix="/exercise-profile", tags=["EXERCISE_PROFILE"]
)
exercise_log_router = APIRouter(prefix="/exercise-log", tags=["EXERCISE_LOG"])

# Group descriptions shown in the API docs.
openapi_tags = [
    {
        "name": "EXERCISE",
        "description": "The exercise catalog, such as Bench Press or Squat.",
    },
    {
        "name": "EXERCISE_PROFILE",
        "description": "A user's current numbers for one exercise, taken from their "
        "latest workout.",
    },
    {
        "name": "EXERCISE_LOG",
        "description": "A profile's workout history, used for the progress graph.",
    },
]

_built = False


def build_router() -> APIRouter:
    from api.routes import sys  # noqa: F401
    from api.routes.v1 import (
        exercise,  # noqa: F401
        exercise_log,  # noqa: F401
        exercise_profile,  # noqa: F401
    )

    global _built

    if _built:
        return base_router

    api_router.include_router(exercise_router)
    api_router.include_router(exercise_profile_router)
    api_router.include_router(exercise_log_router)

    base_router.include_router(api_router)
    base_router.include_router(sys_router)

    _built = True
    return base_router


router = build_router()
