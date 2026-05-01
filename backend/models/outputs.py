from __future__ import annotations
from typing import Literal
from pydantic import BaseModel, Field, computed_field


class Room(BaseModel):
    name: str
    room_type: str
    x: float
    y: float
    width: float
    height: float

    @property
    def area(self) -> float:
        return round(self.width * self.height, 2)


class ArchitecturalElement(BaseModel):
    id: str
    category: Literal["door", "window", "fixture"]
    subtype: str
    room_name: str
    x: float
    y: float
    width: float
    height: float
    wall: Literal["north", "south", "east", "west"] | None = None
    rotation: float = 0.0
    swing: Literal["cw", "ccw"] | None = None
    opens_inward: bool | None = None


class ValidationCheck(BaseModel):
    check_id: str
    category: str
    description: str
    severity: Literal["PASS", "WARN", "FAIL"]
    detail: str | None = None


class ValidationReport(BaseModel):
    checks: list[ValidationCheck] = Field(default_factory=list)

    @computed_field
    @property
    def has_blockers(self) -> bool:
        return any(c.severity == "FAIL" for c in self.checks)

    @computed_field
    @property
    def fail_count(self) -> int:
        return sum(1 for c in self.checks if c.severity == "FAIL")

    @computed_field
    @property
    def warning_count(self) -> int:
        return sum(1 for c in self.checks if c.severity == "WARN")

    @computed_field
    @property
    def pass_count(self) -> int:
        return sum(1 for c in self.checks if c.severity == "PASS")


class FloorPlan(BaseModel):
    id: str
    variation: str
    variation_description: str
    rooms: list[Room]
    total_area: float
    usable_area: float
    terrain_width: float
    terrain_depth: float
    elements: list[ArchitecturalElement] = Field(default_factory=list)
    png_base64: str
    warnings: list[str] = Field(default_factory=list)
    validation: ValidationReport | None = None


class GenerationResponse(BaseModel):
    plans: list[FloorPlan]
    request_id: str
