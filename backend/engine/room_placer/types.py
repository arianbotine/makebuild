"""Tipos de dados fundamentais do layout de cômodos."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class PlacedRoom:
    name: str
    room_type: str
    x: float
    y: float
    width: float
    height: float

    @property
    def area(self) -> float:
        return round(self.width * self.height, 2)

    @property
    def right(self) -> float:
        return self.x + self.width

    @property
    def top(self) -> float:
        return self.y + self.height


@dataclass
class Rect:
    x: float
    y: float
    w: float
    h: float

    @property
    def area(self) -> float:
        return self.w * self.h


@dataclass
class GroupSplit:
    primary_rect: Rect
    attached_rect: Rect
    penalty: float
