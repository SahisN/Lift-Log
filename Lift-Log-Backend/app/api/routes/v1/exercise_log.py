from datetime import date

from errors.docs import error_responses
from errors.errors import (
    CannotDeleteOnlyLog,
    ExerciseLogNotFound,
    ExerciseProfileNotFound,
    InvalidInternalIDError,
)
from fastapi import Depends
from models.ids import ProfileId, UserId
from schemas.exercise_log_schema import (
    CreateExerciseLogRequest,
    DeleteExerciseLogRequest,
    GetExerciseLogResponse,
    ListExerciseLogResponse,
    UpdateExerciseLogRequest,
)
from services.deps.wiring import get_exercise_log_service
from services.exercise_log_service import ExerciseLogService

from api.routes.routers import exercise_log_router


@exercise_log_router.get(
    "/logs",
    status_code=200,
    response_model=ListExerciseLogResponse,
    summary="List a profile's logs",
    responses=error_responses(InvalidInternalIDError, ExerciseProfileNotFound),
)
async def list_exercise_log(
    user_id: str,
    profile_id: str,
    start_date: date,
    end_date: date,
    service: ExerciseLogService = Depends(get_exercise_log_service),
) -> ListExerciseLogResponse:
    """Logs between two dates, both included, oldest first.

    Returns 422 if `end_date` is before `start_date`.
    """
    exercise_logs = await service.list_exercise_log(
        profile_id=ProfileId(profile_id),
        user_id=UserId(user_id),
        start_date=start_date,
        end_date=end_date,
    )
    return ListExerciseLogResponse.from_model(exercise_logs)


@exercise_log_router.post(
    "/create",
    status_code=201,
    response_model=GetExerciseLogResponse,
    summary="Log a workout",
    responses=error_responses(ExerciseProfileNotFound),
)
async def save_exercise_log(
    payload: CreateExerciseLogRequest,
    service: ExerciseLogService = Depends(get_exercise_log_service),
) -> GetExerciseLogResponse:
    """Saves the workout. The profile then shows the log with the latest date."""
    exercise_log = await service.create_exercise_log(payload=payload)
    return GetExerciseLogResponse.from_model(exercise_log)


@exercise_log_router.patch(
    "/update",
    status_code=200,
    response_model=GetExerciseLogResponse,
    summary="Update a log",
    responses=error_responses(ExerciseLogNotFound),
)
async def update_exercise_log(
    payload: UpdateExerciseLogRequest,
    service: ExerciseLogService = Depends(get_exercise_log_service),
) -> GetExerciseLogResponse:
    """Changes only the fields you send."""
    exercise_log = await service.update_exercise_log(payload=payload)
    return GetExerciseLogResponse.from_model(exercise_log)


# POST rather than DELETE: the IDs are sent in the body, and some HTTP clients
# and proxies drop the body of a DELETE request.
@exercise_log_router.post(
    "/delete",
    status_code=204,
    summary="Delete a log",
    responses=error_responses(ExerciseLogNotFound, CannotDeleteOnlyLog),
)
async def delete_exercise_log(
    payload: DeleteExerciseLogRequest,
    service: ExerciseLogService = Depends(get_exercise_log_service),
) -> None:
    """The profile falls back to its latest remaining log.

    The only log can't be deleted.
    """
    await service.delete_exercise_log(payload=payload)
