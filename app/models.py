from typing import Literal
from pydantic import BaseModel, ConfigDict, field_validator, model_validator


class TodoCreate(BaseModel):
    title: str
    description: str | None = None

    @field_validator("title")
    @classmethod
    def title_not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("title cannot be empty or whitespace")
        return v.strip()


class TodoUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    status: Literal["pending", "done"] | None = None

    @field_validator("title")
    @classmethod
    def title_not_empty(cls, v: str | None) -> str | None:
        if v is not None and not v.strip():
            raise ValueError("title cannot be empty or whitespace")
        return v.strip() if v else v

    @model_validator(mode="after")
    def at_least_one_field(self) -> "TodoUpdate":
        if self.title is None and self.description is None and self.status is None:
            raise ValueError("at least one field must be provided")
        return self


class TodoResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str | None
    status: str
    created_at: str
