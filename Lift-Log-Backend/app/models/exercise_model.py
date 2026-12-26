from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import ARRAY, Boolean, String, text
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base

if TYPE_CHECKING:
    from .exercise_profile_model import ExerciseProfileModel


class ExerciseModel(Base):
    __tablename__ = "exercises"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
        index=True,
    )

    exercise_name: Mapped[str] = mapped_column(String, nullable=False, index=True)
    muscle_group: Mapped[list[str]] = mapped_column(
        ARRAY(String), nullable=False, index=True
    )
    category: Mapped[str] = mapped_column(String, nullable=False, index=True)
    is_custom: Mapped[bool] = mapped_column(Boolean, nullable=False, index=True)

    exercise_profiles: Mapped[list[ExerciseProfileModel]] = relationship(
        back_populates="exercise",
    )
