"""Shapes of the request, response and error JSON."""
from datetime import date, datetime, timezone
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field, field_validator


class Status(str, Enum):
    pending = "pending"
    in_progress = "in_progress"
    completed = "completed"


class Priority(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"


class TaskIn(BaseModel):
    """Body accepted by POST and PUT."""

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
        use_enum_values=True,
        validate_default=True,
        json_schema_extra={
            "examples": [
                {
                    "title": "Finish API project",
                    "description": "Write the user guide",
                    "due_date": "2027-01-15",
                    "status": "pending",
                    "priority": "high",
                }
            ]
        },
    )

    title: str = Field(min_length=1, max_length=100)
    description: str | None = Field(None, max_length=500)
    due_date: date | None = None
    status: Status = Status.pending
    priority: Priority = Priority.medium


class TaskOut(TaskIn):
    """A task as returned by the API."""

    model_config = ConfigDict(from_attributes=True, extra="ignore")

    id: int
    created_at: datetime
    updated_at: datetime

    @field_validator("created_at", "updated_at")
    @classmethod
    def mark_as_utc(cls, value: datetime) -> datetime:
        """SQLite drops the time zone, so add UTC back before responding."""
        return value if value.tzinfo else value.replace(tzinfo=timezone.utc)


class ErrorBody(BaseModel):
    code: str
    message: str
    details: list[dict[str, str]] = []


class ErrorOut(BaseModel):
    """Every error response uses this shape."""

    error: ErrorBody
