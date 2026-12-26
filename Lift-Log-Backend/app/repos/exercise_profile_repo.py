from __future__ import annotations

from collections.abc import Sequence

from errors.errors import ExerciseNotFound, ExerciseProfileAlreadyExists
from models.exercise_profile_model import ExerciseProfileModel
from models.ids import ProfileId, UserId
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

# Postgres error codes (SQLSTATE)
_UNIQUE_VIOLATION = "23505"
_FOREIGN_KEY_VIOLATION = "23503"


class ExerciseProfileRepo:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def save(
        self, exercise_profile: ExerciseProfileModel
    ) -> ExerciseProfileModel:
        try:
            self._db.add(exercise_profile)
            await self._db.flush()
            await self._db.refresh(exercise_profile)
            await self._db.refresh(exercise_profile, attribute_names=["exercise"])
            return exercise_profile

        except IntegrityError as e:
            await self._db.rollback()
            sqlstate = getattr(e.orig, "sqlstate", None)
            if sqlstate == _UNIQUE_VIOLATION:
                raise ExerciseProfileAlreadyExists() from e
            if sqlstate == _FOREIGN_KEY_VIOLATION:
                raise ExerciseNotFound() from e
            raise

        except SQLAlchemyError:
            await self._db.rollback()
            raise

    async def get(self, profile_id: ProfileId) -> ExerciseProfileModel | None:
        return await self._db.get(
            ExerciseProfileModel,
            profile_id.value,
            options=[joinedload(ExerciseProfileModel.exercise)],
        )

    async def list(
        self, user_id: UserId, limit: int = 20, offset: int = 0
    ) -> Sequence[ExerciseProfileModel]:
        profile_list = await self._db.execute(
            select(ExerciseProfileModel)
            .options(joinedload(ExerciseProfileModel.exercise))
            .where(ExerciseProfileModel.user_id == user_id.value)
            .order_by(
                ExerciseProfileModel.achieved_date.desc(), ExerciseProfileModel.id
            )
            .limit(limit)
            .offset(offset)
        )

        return list(profile_list.scalars().all())

    async def count(self, user_id: UserId) -> int:
        rows = (
            select(func.count())
            .select_from(ExerciseProfileModel)
            .where(ExerciseProfileModel.user_id == user_id.value)
        )
        db_rows = await self._db.execute(rows)

        return db_rows.scalar_one()
