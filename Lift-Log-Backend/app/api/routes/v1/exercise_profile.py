from errors.docs import error_responses
from errors.errors import (
    ExerciseNotFound,
    ExerciseProfileAlreadyExists,
    ExerciseProfileNotFound,
    InvalidInternalIDError,
)
from fastapi import Depends, Query
from models.ids import ProfileId, UserId
from schemas.exercise_profile_schema import (
    CreateExerciseProfileRequest,
    GetExerciseProfileResponse,
    ListExerciseProfileResponse,
)
from services.deps.wiring import get_exercise_profile_service
from services.exercise_profile_service import ExerciseProfileService

from api.routes.routers import exercise_profile_router


@exercise_profile_router.get(
    "/profiles",
    status_code=200,
    response_model=ListExerciseProfileResponse,
    summary="List a user's profiles",
    responses=error_responses(InvalidInternalIDError),
)
async def list_exercise_profile(
    user_id: str,
    page: int = Query(1, ge=1),
    page_size: int = Query(5, ge=1, le=30),
    service: ExerciseProfileService = Depends(get_exercise_profile_service),
) -> ListExerciseProfileResponse:
    """Newest workout first, one page at a time."""
    exercise_profiles = await service.list_exercise_profile(
        user_id=UserId(user_id), page=page, page_size=page_size
    )
    return ListExerciseProfileResponse.from_model(exercise_profiles)


@exercise_profile_router.get(
    "/{profile_id}",
    status_code=200,
    response_model=GetExerciseProfileResponse,
    summary="Get a profile",
    responses=error_responses(InvalidInternalIDError, ExerciseProfileNotFound),
)
async def get_exercise_profile(
    profile_id: str,
    user_id: str,
    service: ExerciseProfileService = Depends(get_exercise_profile_service),
) -> GetExerciseProfileResponse:
    """The current numbers and exercise details."""
    exercise_profile = await service.get_exercise_profile(
        ProfileId(profile_id), UserId(user_id)
    )
    return GetExerciseProfileResponse.from_model(exercise_profile)


@exercise_profile_router.post(
    "/create",
    status_code=201,
    response_model=GetExerciseProfileResponse,
    summary="Create a profile",
    responses=error_responses(ExerciseNotFound, ExerciseProfileAlreadyExists),
)
async def save_exercise_profile(
    payload: CreateExerciseProfileRequest,
    service: ExerciseProfileService = Depends(get_exercise_profile_service),
) -> GetExerciseProfileResponse:
    """Starts tracking an exercise. The starting numbers become the first log.

    One profile per user and exercise.
    """
    exercise = await service.create_exercise_profile(payload=payload)
    return GetExerciseProfileResponse.from_model(exercise)
