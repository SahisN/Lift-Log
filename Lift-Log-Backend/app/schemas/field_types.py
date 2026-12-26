"""Number limits shared by the exercise profile and exercise log schemas."""

import typing as t

from pydantic import Field

# 0 is allowed for bodyweight exercises.
Weight = t.Annotated[float, Field(ge=0, allow_inf_nan=False)]
Reps = t.Annotated[int, Field(ge=1)]
Sets = t.Annotated[int, Field(ge=1)]
