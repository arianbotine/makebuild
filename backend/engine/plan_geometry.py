"""
Plan Geometry — shared types, constants, and geometry helpers for element planning.

Provides:
  - PlacedElement, RoomContact, ExternalWall, RectZone data structures
  - _ElementIdGen sequential-ID generator
  - Low-level geometry predicates (intersect, overlap, wall zone, placement checks)
  - Room contact and external wall analysis
  - Placement helpers used by doors, windows, and fixtures
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from engine.room_placer import PlacedRoom
from rules.setbacks import UsableArea

WallSide = Literal["north", "south", "east", "west"]

EPS = 1e-3
MIN_CONTACT = 0.45
# Wall alignment tolerance — BSP band boundaries may be off-grid by up to one
# 0.15 m module. Using 0.20 m bridges snap artifacts without creating false contacts
# (adjacent bands have no deliberate gap; rooms in different bands are separated
# by ≥ 0.90 m corridor).
WALL_ALIGN_TOL = 0.20
MIN_DOOR_CONTACT = 0.55
EDGE_MARGIN = 0.15
MIN_CIRCULATION_WIDTH = 0.90


# ---------------------------------------------------------------------------
# Data structures
# ---------------------------------------------------------------------------

@dataclass
class PlacedElement:
    id: str
    category: Literal["door", "window", "fixture"]
    subtype: str
    room_name: str
    x: float
    y: float
    width: float
    height: float
    wall: WallSide | None = None
    rotation: float = 0.0
    swing: Literal["cw", "ccw"] | None = None
    opens_inward: bool | None = None


@dataclass
class RoomContact:
    other_room: str
    side: WallSide
    start: float
    end: float

    @property
    def length(self) -> float:
        return max(0.0, self.end - self.start)


@dataclass
class ExternalWall:
    side: WallSide
    start: float
    end: float

    @property
    def length(self) -> float:
        return max(0.0, self.end - self.start)


@dataclass
class RectZone:
    x: float
    y: float
    w: float
    h: float

    @property
    def area(self) -> float:
        return max(0.0, self.w) * max(0.0, self.h)


class _ElementIdGen:
    def __init__(self) -> None:
        self._i = 0

    def next(self, prefix: str) -> str:
        self._i += 1
        return f"{prefix}_{self._i:03d}"


# ---------------------------------------------------------------------------
# Low-level geometry predicates
# ---------------------------------------------------------------------------

def _intersects(a: RectZone, b: RectZone) -> bool:
    return (
        max(a.x, b.x) < min(a.x + a.w, b.x + b.w) - EPS
        and max(a.y, b.y) < min(a.y + a.h, b.y + b.h) - EPS
    )


def _overlap_area(a: RectZone, b: RectZone) -> float:
    if not _intersects(a, b):
        return 0.0
    ox = max(0.0, min(a.x + a.w, b.x + b.w) - max(a.x, b.x))
    oy = max(0.0, min(a.y + a.h, b.y + b.h) - max(a.y, b.y))
    return ox * oy


def _elem_zone(e: PlacedElement) -> RectZone:
    return RectZone(e.x, e.y, e.width, e.height)


def _centered_zone(room: PlacedRoom, w: float, h: float) -> RectZone:
    ww = min(w, max(0.2, room.width - 0.20))
    hh = min(h, max(0.2, room.height - 0.20))
    return RectZone(room.x + (room.width - ww) / 2, room.y + (room.height - hh) / 2, ww, hh)


def _wall_zone(
    room: PlacedRoom,
    side: WallSide,
    long_dim: float,
    short_dim: float,
    margin: float = 0.12,
) -> RectZone:
    avail_w = max(0.25, room.width - 2 * margin)
    avail_h = max(0.25, room.height - 2 * margin)

    if side in ("north", "south"):
        w = min(long_dim, avail_w)
        h = min(short_dim, avail_h)
        x = room.x + (room.width - w) / 2
        y = room.y + margin if side == "south" else room.y + room.height - margin - h
        return RectZone(x, y, w, h)

    # east/west
    w = min(short_dim, avail_w)
    h = min(long_dim, avail_h)
    x = room.x + margin if side == "west" else room.x + room.width - margin - w
    y = room.y + (room.height - h) / 2
    return RectZone(x, y, w, h)


def _can_place(zone: RectZone, occupied: list[RectZone], clearance: RectZone | None) -> bool:
    if zone.w <= 0 or zone.h <= 0:
        return False
    if clearance is not None and _overlap_area(zone, clearance) > 0.02:
        return False
    return not any(_intersects(zone, o) for o in occupied)


def _try_place_on_walls(
    room: PlacedRoom,
    preferred_sides: tuple[WallSide, ...],
    long_dim: float,
    short_dim: float,
    occupied: list[RectZone],
    clearance: RectZone | None,
) -> tuple[RectZone | None, WallSide | None]:
    all_sides: tuple[WallSide, ...] = ("north", "south", "east", "west")

    for side in preferred_sides + tuple(s for s in all_sides if s not in preferred_sides):
        z = _wall_zone(room, side, long_dim, short_dim)
        if _can_place(z, occupied, clearance):
            return z, side
    return None, None


def _try_place_center(
    room: PlacedRoom,
    w: float,
    h: float,
    occupied: list[RectZone],
    clearance: RectZone | None,
) -> RectZone | None:
    z0 = _centered_zone(room, w, h)
    if _can_place(z0, occupied, clearance):
        return z0

    shifts = [
        (-0.40, 0.0),
        (0.40, 0.0),
        (0.0, -0.40),
        (0.0, 0.40),
        (-0.25, -0.25),
        (0.25, 0.25),
    ]
    for dx, dy in shifts:
        z = RectZone(z0.x + dx, z0.y + dy, z0.w, z0.h)
        if z.x < room.x + 0.08 or z.y < room.y + 0.08:
            continue
        if z.x + z.w > room.x + room.width - 0.08 or z.y + z.h > room.y + room.height - 0.08:
            continue
        if _can_place(z, occupied, clearance):
            return z

    return None


def _clearance_zone(room: PlacedRoom, door_side: WallSide | None) -> RectZone | None:
    if door_side is None:
        return None

    lane_w = min(
        max(MIN_CIRCULATION_WIDTH, room.width * 0.35),
        max(MIN_CIRCULATION_WIDTH, room.width - 0.20),
    )
    lane_h = min(
        max(MIN_CIRCULATION_WIDTH, room.height * 0.35),
        max(MIN_CIRCULATION_WIDTH, room.height - 0.20),
    )
    depth = min(max(1.10, min(room.width, room.height) * 0.45), 1.90)

    if door_side == "south":
        return RectZone(room.x + (room.width - lane_w) / 2, room.y, lane_w, min(depth, room.height))
    if door_side == "north":
        h = min(depth, room.height)
        return RectZone(room.x + (room.width - lane_w) / 2, room.y + room.height - h, lane_w, h)
    if door_side == "west":
        return RectZone(room.x, room.y + (room.height - lane_h) / 2, min(depth, room.width), lane_h)

    # east
    w = min(depth, room.width)
    return RectZone(room.x + room.width - w, room.y + (room.height - lane_h) / 2, w, lane_h)


def _walls_away_from_door(door_side: WallSide | None) -> tuple[WallSide, ...]:
    if door_side == "south":
        return ("north", "east", "west", "south")
    if door_side == "north":
        return ("south", "east", "west", "north")
    if door_side == "east":
        return ("west", "north", "south", "east")
    if door_side == "west":
        return ("east", "north", "south", "west")
    return ("north", "south", "east", "west")


def _opposite(side: WallSide) -> WallSide:
    return {"north": "south", "south": "north", "east": "west", "west": "east"}[side]


# ---------------------------------------------------------------------------
# Room contact and external wall analysis
# ---------------------------------------------------------------------------

def _build_contacts(rooms: list[PlacedRoom]) -> dict[str, list[RoomContact]]:
    contacts: dict[str, list[RoomContact]] = {r.name: [] for r in rooms}

    for i in range(len(rooms)):
        a = rooms[i]
        for j in range(i + 1, len(rooms)):
            b = rooms[j]
            _try_vertical_contact(contacts, a, b, side_a="east", side_b="west")
            _try_vertical_contact(contacts, a, b, side_a="west", side_b="east")
            _try_horizontal_contact(contacts, a, b, side_a="north", side_b="south")
            _try_horizontal_contact(contacts, a, b, side_a="south", side_b="north")

    return contacts


def _try_vertical_contact(
    contacts: dict[str, list[RoomContact]],
    a: PlacedRoom,
    b: PlacedRoom,
    side_a: WallSide,
    side_b: WallSide,
) -> None:
    a_coord = a.x + a.width if side_a == "east" else a.x
    b_coord = b.x if side_b == "west" else b.x + b.width
    if abs(a_coord - b_coord) > WALL_ALIGN_TOL:
        return

    ov0 = max(a.y, b.y)
    ov1 = min(a.y + a.height, b.y + b.height)
    _append_contact(contacts, a, b, side_a, side_b, ov0, ov1)


def _try_horizontal_contact(
    contacts: dict[str, list[RoomContact]],
    a: PlacedRoom,
    b: PlacedRoom,
    side_a: WallSide,
    side_b: WallSide,
) -> None:
    a_coord = a.y + a.height if side_a == "north" else a.y
    b_coord = b.y if side_b == "south" else b.y + b.height
    if abs(a_coord - b_coord) > WALL_ALIGN_TOL:
        return

    ov0 = max(a.x, b.x)
    ov1 = min(a.x + a.width, b.x + b.width)
    _append_contact(contacts, a, b, side_a, side_b, ov0, ov1)


def _append_contact(
    contacts: dict[str, list[RoomContact]],
    a: PlacedRoom,
    b: PlacedRoom,
    side_a: WallSide,
    side_b: WallSide,
    start: float,
    end: float,
) -> None:
    if end - start < MIN_CONTACT:
        return
    contacts[a.name].append(RoomContact(other_room=b.name, side=side_a, start=start, end=end))
    contacts[b.name].append(RoomContact(other_room=a.name, side=side_b, start=start, end=end))


def _build_external_walls(
    rooms: list[PlacedRoom],
    usable_area: UsableArea,
) -> dict[str, list[ExternalWall]]:
    walls: dict[str, list[ExternalWall]] = {r.name: [] for r in rooms}

    min_x = usable_area.x
    max_x = usable_area.x + usable_area.width
    min_y = usable_area.y
    max_y = usable_area.y + usable_area.depth

    for r in rooms:
        if abs(r.y - min_y) <= WALL_ALIGN_TOL:
            walls[r.name].append(ExternalWall("south", r.x, r.x + r.width))
        if abs(r.y + r.height - max_y) <= WALL_ALIGN_TOL:
            walls[r.name].append(ExternalWall("north", r.x, r.x + r.width))
        if abs(r.x - min_x) <= WALL_ALIGN_TOL:
            walls[r.name].append(ExternalWall("west", r.y, r.y + r.height))
        if abs(r.x + r.width - max_x) <= WALL_ALIGN_TOL:
            walls[r.name].append(ExternalWall("east", r.y, r.y + r.height))

    return walls


# ---------------------------------------------------------------------------
# Fixture factory
# ---------------------------------------------------------------------------

def _fixture(id_gen: _ElementIdGen, subtype: str, room: PlacedRoom, zone: RectZone) -> PlacedElement:
    return PlacedElement(
        id=id_gen.next("fixture"),
        category="fixture",
        subtype=subtype,
        room_name=room.name,
        x=round(zone.x, 3),
        y=round(zone.y, 3),
        width=round(max(0.2, zone.w), 3),
        height=round(max(0.2, zone.h), 3),
        rotation=0.0,
    )
