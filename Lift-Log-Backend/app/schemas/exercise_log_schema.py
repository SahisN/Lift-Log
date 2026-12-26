from __future__ import annotations

# Imported as a module because a field named `date` would shadow the type.
import datetime as dt
from collections.abc import Sequence
from uuid import UUID

from models.exercise_log_model import ExerciseLogModel
from pydantic import BaseModel

from schemas.field_types import Reps, Sets, Weight


class CreateExerciseLogRequest(BaseModel):
    user_id: UUID
    profile_id: UUID
    weight: Weight
    reps: Reps
    sets: Sets
    date: dt.date


class UpdateExerciseLogRequest(BaseModel):
    """Fields that are left out (or null) keep their current value."""

    user_id: UUID
    log_id: UUID
    weight: Weight | None = None
    reps: Reps | None = None
    sets: Sets | None = None
    date: dt.date | None = None


class DeleteExerciseLogRequest(BaseModel):
    user_id: UUID
    log_id: UUID


class GetExerciseLogResponse(BaseModel):
    id: str
    profile_id: str
    date: dt.date
    weight: float
    reps: int
    sets: int

    @classmethod
    def from_model(cls, exercise_log: ExerciseLogModel) -> GetExerciseLogResponse:
        return cls(
            id=str(exercise_log.id),
            profile_id=str(exercise_log.exercise_profile_id),
            date=exercise_log.date,
            weight=exercise_log.weight,
            reps=exercise_log.rep,
            sets=exercise_log.sets,
        )


class ListExerciseLogResponse(BaseModel):
    data: list[GetExerciseLogResponse]

    @classmethod
    def from_model(
        cls, exercise_logs: Sequence[ExerciseLogModel]
    ) -> ListExerciseLogResponse:
        return cls(
            data=[GetExerciseLogResponse.from_model(item) for item in exercise_logs]
        )
