from errors.errors import ExerciseProfileNotFound
from models.exercise_log_model import ExerciseLogModel
from models.exercise_profile_model import ExerciseProfileModel
from models.ids import ProfileId, UserId
from repos.exercise_log_repo import ExerciseLogRepo
from repos.exercise_profile_repo import ExerciseProfileRepo
from schemas.exercise_profile_schema import CreateExerciseProfileRequest

from services.pagination_service import PaginatedData, PaginationService


class ExerciseProfileService:
    def __init__(
        self,
        repo: ExerciseProfileRepo,
        log_repo: ExerciseLogRepo,
        pagination: PaginationService,
    ):
        self._repo = repo
        self._log_repo = log_repo
        self._pagination = pagination

    async def get_exercise_profile(
        self, profile_id: ProfileId, user_id: UserId
    ) -> ExerciseProfileModel:
        exercise_profile = await self._repo.get(profile_id)
        if not exercise_profile or exercise_profile.user_id != user_id.value:
            raise ExerciseProfileNotFound
        return exercise_profile

    async def create_exercise_profile(
        self, payload: CreateExerciseProfileRequest
    ) -> ExerciseProfileModel:
        exercise_profile = await self._repo.save(
            ExerciseProfileModel(**payload.model_dump())
        )
        # The starting numbers are the first entry in the profile's history.
        await self._log_repo.save(
            ExerciseLogModel(
                exercise_profile_id=exercise_profile.id,
                weight=exercise_profile.current_weight,
                rep=exercise_profile.current_reps,
                sets=exercise_profile.current_sets,
                date=exercise_profile.achieved_date,
            )
        )
        return exercise_profile

    async def show_log(
        self, exercise_profile: ExerciseProfileModel, exercise_log: ExerciseLogModel
    ) -> None:
        """Make the profile show this log's numbers."""
        exercise_profile.current_weight = exercise_log.weight
        exercise_profile.current_reps = exercise_log.rep
        exercise_profile.current_sets = exercise_log.sets
        exercise_profile.achieved_date = exercise_log.date
        await self._repo.save(exercise_profile)

    async def list_exercise_profile(
        self, user_id: UserId, page: int = 1, page_size: int = 100
    ) -> PaginatedData:
        total = await self._repo.count(user_id=user_id)
        if total <= 0:
            return self._pagination.paginate_list([], page, page_size, total)

        offset = (page - 1) * page_size
        items = await self._repo.list(user_id=user_id, limit=page_size, offset=offset)

        return self._pagination.paginate_list(items, page, page_size, total)
