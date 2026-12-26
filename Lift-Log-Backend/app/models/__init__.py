from .base import Base
from .exercise_log_model import ExerciseLogModel
from .exercise_model import ExerciseModel
from .exercise_profile_model import ExerciseProfileModel

# Importing a model here registers it with Alembic's autogenerate.
__all__ = [
    "Base",
    "ExerciseLogModel",
    "ExerciseModel",
    "ExerciseProfileModel",
]
