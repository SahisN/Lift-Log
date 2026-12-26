from .base_error import BaseError


class InvalidInternalIDError(BaseError):
    status: int = 400
    message: str = "Invalid Internal ID"


class ExerciseNotFound(BaseError):
    status: int = 404
    message: str = "Exercise Not Found"


class ExerciseProfileNotFound(BaseError):
    status: int = 404
    message: str = "Exercise Profile Not Found"


class ExerciseProfileAlreadyExists(BaseError):
    status: int = 409
    message: str = "Exercise Profile Already Exists"


class ExerciseLogNotFound(BaseError):
    status: int = 404
    message: str = "Exercise Log Not Found"


class CannotDeleteOnlyLog(BaseError):
    status: int = 409
    message: str = "Cannot delete the only log of an exercise profile"


class InvalidDateRange(BaseError):
    status: int = 422
    message: str = "end_date must not be before start_date"
