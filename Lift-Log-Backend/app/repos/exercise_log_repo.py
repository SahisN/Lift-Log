from __future__ import annotations

from collections.abc import Sequence
from datetime import date

from models.exercise_log_model import ExerciseLogModel
from models.ids import ExerciseLogId, ProfileId
from sqlalchemy import func, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload


class ExerciseLogRepo:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def save(self, exercise_log: ExerciseLogModel) -> ExerciseLogModel:
        try:
            self._db.add(exercise_log)
            await self._db.flush()
            await self._db.refresh(exercise_log)
            return exercise_log

        except SQLAlchemyError:
            await self._db.rollback()
            raise

    async def get(self, log_id: ExerciseLogId) -> ExerciseLogModel | None:
        return await self._db.get(
            ExerciseLogModel,
            log_id.value,
            options=[joinedload(ExerciseLogModel.profile)],
        )

    async def get_latest(self, profile_id: ProfileId) -> ExerciseLogModel | None:
        """The log with the latest date; on the same date, the last one created."""
        result = await self._db.execute(
            select(ExerciseLogModel)
            .where(ExerciseLogModel.exercise_profile_id == profile_id.value)
            .order_by(
                ExerciseLogModel.date.desc(),
                ExerciseLogModel.created_at.desc(),
                ExerciseLogModel.id.desc(),
            )
            .limit(1)
        )
        return result.scalar_one_or_none()

    async def count(self, profile_id: ProfileId) -> int:
        result = await self._db.execute(
            select(func.count())
            .select_from(ExerciseLogModel)
            .where(ExerciseLogModel.exercise_profile_id == profile_id.value)
        )
        return result.scalar_one()

    async def delete(self, exercise_log: ExerciseLogModel) -> None:
        await self._db.delete(exercise_log)
        await self._db.flush()

    async def list(
        self, profile_id: ProfileId, start_date: date, end_date: date
    ) -> Sequence[ExerciseLogModel]:
        """Logs from start_date to end_date, both included, oldest first."""
        result = await self._db.execute(
            select(ExerciseLogModel)
            .where(
                ExerciseLogModel.exercise_profile_id == profile_id.value,
                ExerciseLogModel.date.between(start_date, end_date),
            )
            .order_by(
                ExerciseLogModel.date, ExerciseLogModel.created_at, ExerciseLogModel.id
            )
        )

        return list(result.scalars().all())
