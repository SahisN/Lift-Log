from fastapi import Depends
from repos.deps.wiring import (
    get_exercise_log_repo,
    get_exercise_profile_repo,
    get_exercise_repo,
)
from repos.exercise_log_repo import ExerciseLogRepo
from repos.exercise_profile_repo import ExerciseProfileRepo
from repos.exercise_repo import ExerciseRepo
from services.exercise_log_service import ExerciseLogService
from services.exercise_profile_service import ExerciseProfileService
from services.exercise_service import ExerciseService
from services.pagination_service import PaginationService


def get_exercise_service(
    exercise_repo: ExerciseRepo = Depends(get_exercise_repo),
) -> ExerciseService:
    return ExerciseService(exercise_repo, PaginationService())


def get_exercise_profile_service(
    exercise_profile_repo: ExerciseProfileRepo = Depends(get_exercise_profile_repo),
    exercise_log_repo: ExerciseLogRepo = Depends(get_exercise_log_repo),
) -> ExerciseProfileService:
    return ExerciseProfileService(
        exercise_profile_repo, exercise_log_repo, PaginationService()
    )


def get_exercise_log_service(
    exercise_log_repo: ExerciseLogRepo = Depends(get_exercise_log_repo),
    profile_service: ExerciseProfileService = Depends(get_exercise_profile_service),
) -> ExerciseLogService:
    return ExerciseLogService(exercise_log_repo, profile_service)
