"""
Architectural Elements Planner — orchestrates door, window, and fixture placement.

Adds functional building elements over an existing room layout:
  - Doors: rule-based spanning-tree placement (see engine.doors_planner)
  - Windows: placed on external walls with NBR 15575 area enforcement
  - Fixtures and furniture: per-room ergonomic placement
"""

from __future__ import annotations

from engine.room_placer import PlacedRoom
from rules.setbacks import UsableArea
from engine.plan_geometry import (
    PlacedElement,
    RectZone,
    WallSide,
    ExternalWall,
    _ElementIdGen,
    _elem_zone,
    _wall_zone,
    _can_place,
    _try_place_on_walls,
    _try_place_center,
    _clearance_zone,
    _walls_away_from_door,
    _opposite,
    _build_contacts,
    _build_external_walls,
    _fixture,
)
from engine.doors_planner import plan_doors

WINDOW_WIDTHS: dict[str, float] = {
    "living_room": 1.50,
    "dining_room": 1.30,
    "bedroom": 1.20,
    "suite": 1.20,
    "office": 1.20,
    "kitchen": 1.00,
    "laundry": 0.90,
    "bathroom": 0.60,
    "bathroom_suite": 0.60,
    "default": 1.00,
}

WINDOW_ENABLED_TYPES: set[str] = {
    "living_room",
    "dining_room",
    "bedroom",
    "suite",
    "office",
    "kitchen",
    "laundry",
    "bathroom",
    "bathroom_suite",
}


def _window_width_for(room_type: str) -> float:
    return WINDOW_WIDTHS.get(room_type, WINDOW_WIDTHS["default"])



# ---------------------------------------------------------------------------
# Windows
# ---------------------------------------------------------------------------

def _plan_windows(
    rooms: list[PlacedRoom],
    external_walls: dict[str, list[ExternalWall]],
    doors: list[PlacedElement],
    id_gen: _ElementIdGen,
) -> list[PlacedElement]:
    elements: list[PlacedElement] = []
    door_ranges = _collect_door_ranges(doors)

    for room in rooms:
        selected = _select_window_wall(room, external_walls)
        if selected is None:
            continue

        count = _window_count_for(room, selected)
        base_width = _window_width_for(room.room_type)

        for center in _window_centers(selected, count):
            w = min(base_width, selected.length * (0.55 if count == 2 else 0.85))
            w = max(0.55, w)

            seg0 = center - w / 2
            seg1 = center + w / 2
            if _is_blocked_by_door(room.name, selected.side, seg0, seg1, door_ranges):
                continue

            x, y = _window_anchor(room, selected.side, seg0)
            elements.append(PlacedElement(
                id=id_gen.next("window"),
                category="window",
                subtype="sliding_window" if room.room_type in ("living_room", "dining_room") else "casement_window",
                room_name=room.name,
                x=x,
                y=y,
                width=round(w, 3),
                height=0.12,
                wall=selected.side,
            ))

    return elements


def _enforce_window_area_ratio(
    rooms: list[PlacedRoom],
    external_walls: dict[str, list[ExternalWall]],
    windows: list[PlacedElement],
    id_gen: _ElementIdGen,
    doors: list[PlacedElement] | None = None,
) -> list[PlacedElement]:
    """
    Ensures total window area per room ≥ 1/8 of floor area (NBR 15575).
    If insufficient, attempts to widen the existing window or add a second one.
    """
    _WINDOW_HEIGHT_ASSUMED = 1.20   # Standard window opening height for area calculation
    MIN_RATIO = 1.0 / 8.0

    # Build door ranges from actual doors (avoid placing windows over doors)
    if doors:
        door_ranges = _collect_door_ranges(doors)
    else:
        door_ranges = {}

    def win_area(room_name: str) -> float:
        return sum(
            e.width * _WINDOW_HEIGHT_ASSUMED
            for e in windows
            if e.category == "window" and e.room_name == room_name
        )

    extra_windows: list[PlacedElement] = []
    for room in rooms:
        if room.room_type not in WINDOW_ENABLED_TYPES:
            continue
        floor_area = room.width * room.height
        if floor_area <= 0:
            continue
        needed_area = floor_area * MIN_RATIO
        current = win_area(room.name)
        if current >= needed_area - 1e-3:
            continue

        walls = [w for w in external_walls.get(room.name, []) if w.length >= 0.8]
        all_windows = list(windows) + extra_windows

        def current_area_total() -> float:
            return sum(
                e.width * _WINDOW_HEIGHT_ASSUMED
                for e in all_windows
                if e.category == "window" and e.room_name == room.name
            )

        # Try to place extra windows (up to 3 total) until area requirement is met
        attempts = 0
        while current_area_total() < needed_area - 1e-3 and attempts < 3:
            attempts += 1
            placed_this_pass = False
            existing_sides = {e.wall for e in all_windows if e.room_name == room.name and e.category == "window"}

            # First try a wall that doesn't yet have a window
            for wall in sorted(walls, key=lambda w: w.length, reverse=True):
                if wall.side in existing_sides:
                    continue
                extra_w = min(1.20, wall.length * 0.75)
                extra_w = max(0.60, extra_w)
                center = (wall.start + wall.end) / 2
                seg0 = center - extra_w / 2
                seg1 = center + extra_w / 2
                if _is_blocked_by_door(room.name, wall.side, seg0, seg1, door_ranges):
                    # Try offset positions when center is blocked
                    for seg0_try in [wall.start + 0.10, wall.end - extra_w - 0.10]:
                        seg1_try = seg0_try + extra_w
                        if seg1_try > wall.end - 0.10 or seg0_try < wall.start + 0.05:
                            continue
                        if not _is_blocked_by_door(room.name, wall.side, seg0_try, seg1_try, door_ranges):
                            seg0, seg1 = seg0_try, seg1_try
                            break
                    else:
                        continue
                x, y = _window_anchor(room, wall.side, seg0)
                win_el = PlacedElement(
                    id=id_gen.next("window"),
                    category="window",
                    subtype="casement_window",
                    room_name=room.name,
                    x=x,
                    y=y,
                    width=round(extra_w, 3),
                    height=0.12,
                    wall=wall.side,
                )
                extra_windows.append(win_el)
                all_windows.append(win_el)
                placed_this_pass = True
                break

            if not placed_this_pass:
                # All new-side options exhausted; try a second window on the longest existing-side wall
                for wall in sorted(walls, key=lambda w: w.length, reverse=True):
                    if wall.side not in existing_sides or wall.length < 0.90:
                        continue
                    extra_w = min(1.20, wall.length * 0.55)
                    extra_w = max(0.60, extra_w)
                    # Try left-side offset
                    seg0 = wall.start + 0.10
                    seg1 = seg0 + extra_w
                    if seg1 > wall.end - 0.10:
                        break
                    if _is_blocked_by_door(room.name, wall.side, seg0, seg1, door_ranges):
                        seg0 = wall.end - extra_w - 0.10
                        seg1 = seg0 + extra_w
                        if seg0 < wall.start + 0.05:
                            break
                        if _is_blocked_by_door(room.name, wall.side, seg0, seg1, door_ranges):
                            break
                    x, y = _window_anchor(room, wall.side, seg0)
                    win_el = PlacedElement(
                        id=id_gen.next("window"),
                        category="window",
                        subtype="casement_window",
                        room_name=room.name,
                        x=x,
                        y=y,
                        width=round(extra_w, 3),
                        height=0.12,
                        wall=wall.side,
                    )
                    extra_windows.append(win_el)
                    all_windows.append(win_el)
                    placed_this_pass = True
                    break

            if not placed_this_pass:
                break  # No more windows can be placed

    return windows + extra_windows


def _collect_door_ranges(doors: list[PlacedElement]) -> dict[tuple[str, WallSide], list[tuple[float, float]]]:
    ranges: dict[tuple[str, WallSide], list[tuple[float, float]]] = {}
    for d in doors:
        if d.wall is None:
            continue
        span = (d.x, d.x + d.width) if d.wall in ("north", "south") else (d.y, d.y + d.width)
        ranges.setdefault((d.room_name, d.wall), []).append(span)
    return ranges


def _select_window_wall(room: PlacedRoom, external_walls: dict[str, list[ExternalWall]]) -> ExternalWall | None:
    if room.room_type not in WINDOW_ENABLED_TYPES:
        return None
    walls = [w for w in external_walls.get(room.name, []) if w.length >= 0.8]
    return max(walls, key=lambda w: w.length) if walls else None


def _window_count_for(room: PlacedRoom, wall: ExternalWall) -> int:
    return 2 if room.room_type in ("living_room", "dining_room") and wall.length >= 4.6 else 1


def _window_centers(wall: ExternalWall, count: int) -> list[float]:
    if count <= 1:
        return [(wall.start + wall.end) / 2]
    length = wall.end - wall.start
    return [wall.start + length / 3, wall.start + 2 * length / 3]


def _is_blocked_by_door(
    room_name: str,
    side: WallSide,
    seg0: float,
    seg1: float,
    door_ranges: dict[tuple[str, WallSide], list[tuple[float, float]]],
) -> bool:
    return any(max(seg0, d0) < min(seg1, d1) for d0, d1 in door_ranges.get((room_name, side), []))


def _window_anchor(room: PlacedRoom, side: WallSide, seg0: float) -> tuple[float, float]:
    if side in ("north", "south"):
        return round(seg0, 3), round(room.top if side == "north" else room.y, 3)
    return round(room.right if side == "east" else room.x, 3), round(seg0, 3)


# ---------------------------------------------------------------------------
# Fixtures + furniture (furniture-aware circulation)
# ---------------------------------------------------------------------------

FURNITURE_MIN_FIT: dict[str, tuple[float, float]] = {
    "living_room": (2.70, 3.00),
    "dining_room": (2.00, 2.20),
    "bedroom": (2.30, 2.80),
    "suite": (2.40, 3.00),
    "office": (1.90, 2.20),
    "kitchen": (1.80, 2.40),
    "laundry": (1.50, 2.00),
    "bathroom": (1.20, 1.80),
    "bathroom_suite": (1.20, 1.80),
    "bathroom_full": (1.20, 1.80),
    "bathroom_social": (0.90, 1.40),
}


def _zone_inside_room(room: PlacedRoom, zone: RectZone, eps: float = 1e-3) -> bool:
    return (
        zone.x >= room.x - eps
        and zone.y >= room.y - eps
        and zone.x + zone.w <= room.right + eps
        and zone.y + zone.h <= room.top + eps
    )


def _room_too_compact_for_furniture(room: PlacedRoom) -> bool:
    req = FURNITURE_MIN_FIT.get(room.room_type)
    if req is None:
        return False
    short_req, long_req = req
    short_side = min(room.width, room.height)
    long_side = max(room.width, room.height)
    return short_side < short_req * 0.85 or long_side < long_req * 0.85


def _add_fixture(
    elems: list[PlacedElement],
    occupied: list[RectZone],
    id_gen: _ElementIdGen,
    subtype: str,
    room: PlacedRoom,
    zone: RectZone | None,
    clearance: RectZone | None,
) -> PlacedElement | None:
    if zone is None:
        return None
    if not _zone_inside_room(room, zone):
        return None
    if not _can_place(zone, occupied, clearance):
        return None

    el = _fixture(id_gen, subtype, room, zone)
    elems.append(el)
    occupied.append(_elem_zone(el))
    return el


def _place_wall_item(
    elems: list[PlacedElement],
    room: PlacedRoom,
    subtype: str,
    preferred_sides: tuple[WallSide, ...],
    long_dim: float,
    short_dim: float,
    id_gen: _ElementIdGen,
    occupied: list[RectZone],
    clearance: RectZone | None,
    warnings: list[str],
    *,
    required: bool,
    allow_center_fallback: bool = False,
) -> tuple[PlacedElement | None, WallSide | None]:
    scales = (1.00, 0.94, 0.88, 0.82)
    min_long = max(0.55, long_dim * 0.72)
    min_short = max(0.35, short_dim * 0.72)

    for scale in scales:
        ld = max(min_long, long_dim * scale)
        sd = max(min_short, short_dim * scale)
        zone, side = _try_place_on_walls(room, preferred_sides, ld, sd, occupied, clearance)
        el = _add_fixture(elems, occupied, id_gen, subtype, room, zone, clearance)
        if el is not None:
            return el, side

    if allow_center_fallback:
        for scale in scales:
            ld = max(min_long, long_dim * scale)
            sd = max(min_short, short_dim * scale)
            for w, h in ((ld, sd), (sd, ld)):
                zone = _try_place_center(room, w, h, occupied, clearance)
                el = _add_fixture(elems, occupied, id_gen, subtype, room, zone, clearance)
                if el is not None:
                    return el, None

    if required:
        warnings.append(f"{room.name}: não foi possível posicionar {subtype} sem colisões")
    return None, None


def _place_center_item(
    elems: list[PlacedElement],
    room: PlacedRoom,
    subtype: str,
    width: float,
    height: float,
    id_gen: _ElementIdGen,
    occupied: list[RectZone],
    clearance: RectZone | None,
    warnings: list[str],
    *,
    required: bool,
) -> PlacedElement | None:
    scales = (1.00, 0.94, 0.88, 0.82)
    min_w = max(0.55, width * 0.72)
    min_h = max(0.55, height * 0.72)

    for scale in scales:
        w = max(min_w, width * scale)
        h = max(min_h, height * scale)
        for ww, hh in ((w, h), (h, w)):
            zone = _try_place_center(room, ww, hh, occupied, clearance)
            el = _add_fixture(elems, occupied, id_gen, subtype, room, zone, clearance)
            if el is not None:
                return el

    if required:
        warnings.append(f"{room.name}: não foi possível posicionar {subtype} de forma funcional")
    return None

def _plan_fixtures(
    rooms: list[PlacedRoom],
    door_sides: dict[str, WallSide],
    id_gen: _ElementIdGen,
    warnings: list[str],
) -> list[PlacedElement]:
    fixtures: list[PlacedElement] = []

    for room in rooms:
        if room.room_type == "hallway":
            continue

        door_side = door_sides.get(room.name)
        clearance = _clearance_zone(room, door_side)
        occupied: list[RectZone] = []

        if room.room_type in ("bathroom", "bathroom_suite", "bathroom_full", "bathroom_social"):
            new_items = _bathroom_fixtures(room, door_side, id_gen, occupied, clearance, warnings)
        elif room.room_type == "kitchen":
            new_items = _kitchen_fixtures(room, door_side, id_gen, occupied, clearance, warnings)
        elif room.room_type == "laundry":
            new_items = _laundry_fixtures(room, door_side, id_gen, occupied, clearance, warnings)
        else:
            new_items = []

        fixtures.extend(new_items)
        occupied.extend(_elem_zone(e) for e in new_items)

        furniture = _room_furniture(room, door_side, id_gen, occupied, clearance, warnings)
        fixtures.extend(furniture)

        if room.room_type in ("living_room", "dining_room", "bedroom", "suite", "office") and _room_too_compact_for_furniture(room):
            warnings.append(
                f"{room.name}: dimensões limitam mobiliário ergonômico; considerar reduzir programa ou ampliar área deste ambiente"
            )

    return fixtures


def _bathroom_fixtures(
    room: PlacedRoom,
    door_side: WallSide | None,
    id_gen: _ElementIdGen,
    occupied: list[RectZone],
    clearance: RectZone | None,
    warnings: list[str],
) -> list[PlacedElement]:
    elems: list[PlacedElement] = []

    pref = _walls_away_from_door(door_side)

    _place_wall_item(
        elems, room, "sink_bath", pref,
        long_dim=0.60, short_dim=0.45,
        id_gen=id_gen, occupied=occupied, clearance=clearance,
        warnings=warnings, required=True,
    )
    _place_wall_item(
        elems, room, "toilet", pref,
        long_dim=0.72, short_dim=0.45,
        id_gen=id_gen, occupied=occupied, clearance=clearance,
        warnings=warnings, required=True,
    )
    _place_wall_item(
        elems, room, "shower", pref,
        long_dim=0.90, short_dim=0.90,
        id_gen=id_gen, occupied=occupied, clearance=clearance,
        warnings=warnings,
        required=room.room_type != "bathroom_social",
        allow_center_fallback=True,
    )

    return elems


def _kitchen_fixtures(
    room: PlacedRoom,
    door_side: WallSide | None,
    id_gen: _ElementIdGen,
    occupied: list[RectZone],
    clearance: RectZone | None,
    warnings: list[str],
) -> list[PlacedElement]:
    elems: list[PlacedElement] = []
    pref = _walls_away_from_door(door_side)

    _place_wall_item(
        elems, room, "sink_kitchen", pref,
        long_dim=0.95, short_dim=0.60,
        id_gen=id_gen, occupied=occupied, clearance=clearance,
        warnings=warnings, required=True,
    )
    _place_wall_item(
        elems, room, "stove", pref,
        long_dim=0.85, short_dim=0.60,
        id_gen=id_gen, occupied=occupied, clearance=clearance,
        warnings=warnings, required=True,
    )

    return elems


def _laundry_fixtures(
    room: PlacedRoom,
    door_side: WallSide | None,
    id_gen: _ElementIdGen,
    occupied: list[RectZone],
    clearance: RectZone | None,
    warnings: list[str],
) -> list[PlacedElement]:
    elems: list[PlacedElement] = []
    pref = _walls_away_from_door(door_side)

    sink, _ = _place_wall_item(
        elems, room, "sink_utility", pref,
        long_dim=0.75, short_dim=0.55,
        id_gen=id_gen, occupied=occupied, clearance=clearance,
        warnings=warnings, required=False,
    )
    washer, _ = _place_wall_item(
        elems, room, "washer", pref,
        long_dim=0.75, short_dim=0.70,
        id_gen=id_gen, occupied=occupied, clearance=clearance,
        warnings=warnings, required=False,
    )
    if sink is None and washer is None:
        warnings.append(f"{room.name}: lavanderia sem equipamento principal por falta de espaço útil")

    return elems


def _room_furniture(
    room: PlacedRoom,
    door_side: WallSide | None,
    id_gen: _ElementIdGen,
    occupied: list[RectZone],
    clearance: RectZone | None,
    warnings: list[str],
) -> list[PlacedElement]:
    if room.room_type == "living_room":
        return _living_furniture(room, door_side, id_gen, occupied, clearance, warnings)
    if room.room_type == "dining_room":
        return _dining_furniture(room, id_gen, occupied, clearance, warnings)
    if room.room_type in ("bedroom", "suite"):
        return _bedroom_furniture(room, door_side, id_gen, occupied, clearance, room.room_type, warnings)
    if room.room_type == "office":
        return _office_furniture(room, door_side, id_gen, occupied, clearance, warnings)

    if room.room_type in ("living_room", "bedroom", "suite", "dining_room", "office") and _room_too_compact_for_furniture(room):
        warnings.append(f"{room.name}: dimensões compactas podem limitar mobiliário e circulação")
    return []


def _living_furniture(
    room: PlacedRoom,
    door_side: WallSide | None,
    id_gen: _ElementIdGen,
    occupied: list[RectZone],
    clearance: RectZone | None,
    warnings: list[str],
) -> list[PlacedElement]:
    elems: list[PlacedElement] = []
    pref = _walls_away_from_door(door_side)

    sofa, sofa_side = _place_wall_item(
        elems, room, "sofa", pref,
        long_dim=2.20, short_dim=0.90,
        id_gen=id_gen, occupied=occupied, clearance=clearance,
        warnings=warnings, required=True,
    )

    if sofa is not None and sofa_side is not None:
        tv_side = _opposite(sofa_side)
        _place_wall_item(
            elems, room, "tv_panel", (tv_side,),
            long_dim=1.60, short_dim=0.35,
            id_gen=id_gen, occupied=occupied, clearance=clearance,
            warnings=warnings, required=False,
        )

    if room.area >= 9.0:
        _place_center_item(
            elems, room, "coffee_table",
            width=1.00, height=0.60,
            id_gen=id_gen, occupied=occupied, clearance=clearance,
            warnings=warnings, required=False,
        )

    return elems


def _dining_furniture(
    room: PlacedRoom,
    id_gen: _ElementIdGen,
    occupied: list[RectZone],
    clearance: RectZone | None,
    warnings: list[str],
) -> list[PlacedElement]:
    elems: list[PlacedElement] = []

    table_w = min(1.80, max(1.20, room.width * 0.45))
    table_h = min(1.00, max(0.80, room.height * 0.35))

    table = _place_center_item(
        elems, room, "dining_table",
        width=table_w, height=table_h,
        id_gen=id_gen, occupied=occupied, clearance=clearance,
        warnings=warnings, required=False,
    )
    if table is None:
        _place_wall_item(
            elems, room, "dining_table", ("north", "south", "east", "west"),
            long_dim=table_w, short_dim=table_h,
            id_gen=id_gen, occupied=occupied, clearance=clearance,
            warnings=warnings, required=True,
            allow_center_fallback=False,
        )

    return elems


def _bedroom_furniture(
    room: PlacedRoom,
    door_side: WallSide | None,
    id_gen: _ElementIdGen,
    occupied: list[RectZone],
    clearance: RectZone | None,
    room_type: str,
    warnings: list[str],
) -> list[PlacedElement]:
    elems: list[PlacedElement] = []
    pref = _walls_away_from_door(door_side)

    bed_long = 2.00
    bed_short = 1.58 if room_type == "suite" else 1.40

    bed, bed_side = _place_wall_item(
        elems, room, "bed", pref,
        long_dim=bed_long, short_dim=bed_short,
        id_gen=id_gen, occupied=occupied, clearance=clearance,
        warnings=warnings, required=True,
        allow_center_fallback=True,
    )

    wardrobe_pref: tuple[WallSide, ...]
    if bed_side in ("north", "south"):
        wardrobe_pref = ("east", "west")
    elif bed_side in ("east", "west"):
        wardrobe_pref = ("north", "south")
    else:
        wardrobe_pref = pref

    _place_wall_item(
        elems, room, "wardrobe", wardrobe_pref,
        long_dim=1.60, short_dim=0.60,
        id_gen=id_gen, occupied=occupied, clearance=clearance,
        warnings=warnings, required=False,
    )

    if bed is None:
        warnings.append(f"{room.name}: dormitório sem layout ergonômico completo; revisar dimensões do ambiente")

    return elems


def _office_furniture(
    room: PlacedRoom,
    door_side: WallSide | None,
    id_gen: _ElementIdGen,
    occupied: list[RectZone],
    clearance: RectZone | None,
    warnings: list[str],
) -> list[PlacedElement]:
    elems: list[PlacedElement] = []
    pref = _walls_away_from_door(door_side)
    _place_wall_item(
        elems, room, "desk", pref,
        long_dim=1.40, short_dim=0.70,
        id_gen=id_gen, occupied=occupied, clearance=clearance,
        warnings=warnings, required=True,
        allow_center_fallback=True,
    )

    _place_wall_item(
        elems, room, "wardrobe", ("east", "west", "north", "south"),
        long_dim=1.00, short_dim=0.35,
        id_gen=id_gen, occupied=occupied, clearance=clearance,
        warnings=warnings, required=False,
    )

    return elems

# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def plan_architectural_elements(
    rooms: list[PlacedRoom],
    usable_area: UsableArea,
) -> tuple[list[PlacedElement], list[str]]:
    """
    Build all architectural elements for a given room layout.

    Returns:
      (elements, warnings)
    """
    warnings: list[str] = []
    if not rooms:
        return [], warnings

    id_gen = _ElementIdGen()
    room_by_name = {r.name: r for r in rooms}

    contacts = _build_contacts(rooms)
    external_walls = _build_external_walls(rooms, usable_area)

    doors, door_sides = plan_doors(rooms, room_by_name, contacts, external_walls, id_gen, warnings)
    windows = _plan_windows(rooms, external_walls, doors, id_gen)
    windows = _enforce_window_area_ratio(rooms, external_walls, windows, id_gen, doors=doors)
    fixtures = _plan_fixtures(rooms, door_sides, id_gen, warnings)

    elements: list[PlacedElement] = [*doors, *windows, *fixtures]
    return elements, warnings
