import datetime as dt
from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import Date, DateTime, Float, ForeignKey, Integer, text
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base

if TYPE_CHECKING:
    from .exercise_profile_model import ExerciseProfileModel


class ExerciseLogModel(Base):
    __tablename__ = "exercise_logs"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        primary_key=True,
        server_default=text("gen_random_uuid()"),
        index=True,
    )

    exercise_profile_id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True),
        ForeignKey("exercise_profiles.id"),
        nullable=False,
        index=True,
    )

    weight: Mapped[float] = mapped_column(Float, nullable=False)
    rep: Mapped[int] = mapped_column(Integer, nullable=False)
    sets: Mapped[int] = mapped_column(Integer, nullable=False)
    date: Mapped[dt.date] = mapped_column(Date, nullable=False)

    # Tells apart several logs on the same date.
    created_at: Mapped[dt.datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=text("now()")
    )

    profile: Mapped[ExerciseProfileModel] = relationship(back_populates="logs")
