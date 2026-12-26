from collections.abc import Sequence
from datetime import date
from uuid import UUID

from errors.errors import (
    CannotDeleteOnlyLog,
    ExerciseLogNotFound,
    InvalidDateRange,
)
from models.exercise_log_model import ExerciseLogModel
from models.exercise_profile_model import ExerciseProfileModel
from models.ids import ExerciseLogId, ProfileId, UserId
from repos.exercise_log_repo import ExerciseLogRepo
from schemas.exercise_log_schema import (
    CreateExerciseLogRequest,
    DeleteExerciseLogRequest,
    UpdateExerciseLogRequest,
)

from services.exercise_profile_service import ExerciseProfileService


class ExerciseLogService:
    def __init__(self, repo: ExerciseLogRepo, profile_service: ExerciseProfileService):
        self._repo = repo
        self._profile_service = profile_service

    async def create_exercise_log(
        self, payload: CreateExerciseLogRequest
    ) -> ExerciseLogModel:
        profile = await self._profile_service.get_exercise_profile(
            ProfileId(payload.profile_id), UserId(payload.user_id)
        )
        exercise_log = await self._repo.save(
            ExerciseLogModel(
                exercise_profile_id=profile.id,
                weight=payload.weight,
                rep=payload.reps,
                sets=payload.sets,
                date=payload.date,
            )
        )
        await self._sync_profile(profile)
        return exercise_log

    async def update_exercise_log(
        self, payload: UpdateExerciseLogRequest
    ) -> ExerciseLogModel:
        exercise_log = await self._get_owned_log(payload.log_id, payload.user_id)
        profile = exercise_log.profile

        if payload.weight is not None:
            exercise_log.weight = payload.weight
        if payload.reps is not None:
            exercise_log.rep = payload.reps
        if payload.sets is not None:
            exercise_log.sets = payload.sets
        if payload.date is not None:
            exercise_log.date = payload.date

        exercise_log = await self._repo.save(exercise_log)
        await self._sync_profile(profile)
        return exercise_log

    async def delete_exercise_log(self, payload: DeleteExerciseLogRequest) -> None:
        exercise_log = await self._get_owned_log(payload.log_id, payload.user_id)
        profile = exercise_log.profile

        # Without any logs, the profile would have nothing to show.
        if await self._repo.count(ProfileId(profile.id)) <= 1:
            raise CannotDeleteOnlyLog()

        await self._repo.delete(exercise_log)
        await self._sync_profile(profile)

    async def list_exercise_log(
        self,
        profile_id: ProfileId,
        user_id: UserId,
        start_date: date,
        end_date: date,
    ) -> Sequence[ExerciseLogModel]:
        if end_date < start_date:
            raise InvalidDateRange()

        # Raises if the profile doesn't exist or belongs to another user.
        await self._profile_service.get_exercise_profile(profile_id, user_id)
        return await self._repo.list(profile_id, start_date, end_date)

    async def _get_owned_log(self, log_id: UUID, user_id: UUID) -> ExerciseLogModel:
        exercise_log = await self._repo.get(ExerciseLogId(log_id))
        if not exercise_log or exercise_log.profile.user_id != user_id:
            raise ExerciseLogNotFound()
        return exercise_log

    async def _sync_profile(self, profile: ExerciseProfileModel) -> None:
        """Keep the profile showing its latest log after the history changes."""
        latest = await self._repo.get_latest(ProfileId(profile.id))
        if latest:
            await self._profile_service.show_log(profile, latest)
