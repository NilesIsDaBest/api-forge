from __future__ import annotations

from typing import Any, Literal
from pydantic import BaseModel, Field

FieldType = Literal["string", "integer", "number", "boolean"]


class FieldSpec(BaseModel):
    name: str
    type: FieldType
    required: bool = True
    min_value: float | None = None
    max_value: float | None = None
    min_length: int | None = None


class EndpointSpec(BaseModel):
    method: Literal["GET", "POST", "PUT", "PATCH", "DELETE"] = "POST"
    path: str
    fields: list[FieldSpec] = Field(default_factory=list)


class SynthesizedCase(BaseModel):
    name: str
    kind: Literal["happy", "missing_required", "wrong_type", "boundary_low", "boundary_high"]
    payload: dict[str, Any]
    expected_status: int

