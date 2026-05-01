"""
Estratégias de layout BSP: Compacta, Padrão, Ampla e ponto de entrada place_rooms().

Cada estratégia distribui os cômodos em zonas (social / serviço / íntimo)
dentro da área edificável usando divisões BSP com diferentes heurísticas.
"""

from __future__ import annotations

from rules.setbacks import UsableArea, WALL_THICKNESS, CORRIDOR_MIN_WIDTH, CORRIDOR_IDEAL_WIDTH
from rules.room_sizes import snap_to_grid, get_room_min_dims, MIN_FRONT_DIMENSION, MIN_AREAS
from engine.room_specs import RoomSpec, RoomGroup, build_room_specs, build_room_groups, sort_by_adjacency
from engine.room_placer.types import PlacedRoom, Rect
from engine.room_placer.bsp import (
    MIN_SLOT, HALLWAY_NAME,
    _split_index_by_area, _bsp_child_rects, _bsp_fill,
    _enforce_proportion, _place_group, _fit_room, _build_hall,
)


FURNITURE_FIT_MIN: dict[str, tuple[float, float]] = {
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

OPEN_PLAN_MIN_AREA = 20.0
SPINE_MIN_WIDTH = 5.8
SPINE_MAX_WIDTH = 9.0
SPINE_MIN_DEPTH = 8.0
SPINE_SOCIAL_MIN_WIDTH = 2.20
SPINE_INTIMATE_MIN_WIDTH = 2.55


def _is_bathroom_type(room_type: str) -> bool:
    return room_type in ("bathroom", "bathroom_suite", "bathroom_social", "bathroom_full")


def _should_use_residential_spine(specs: list[RoomSpec], ua: UsableArea) -> bool:
    """
    Use side-corridor spine on narrow residential footprints.

    This approximates common technical plans: social/service strip + circulation
    spine + intimate strip, improving privacy and hallway access realism.
    """
    has_garage = any(spec.room_type == "garage" for spec in specs)
    bedrooms = sum(1 for spec in specs if spec.room_type in ("bedroom", "suite"))
    has_intimate = any(spec.zone == "intimate" for spec in specs)

    if has_garage or bedrooms < 2 or not has_intimate:
        return False

    return (
        ua.width >= SPINE_MIN_WIDTH
        and ua.width <= SPINE_MAX_WIDTH
        and ua.depth >= SPINE_MIN_DEPTH
    )


def _stacked_axis_min(group: RoomGroup, axis: str) -> float:
    specs = [group.primary, *group.attached]
    if axis == "horizontal":
        return max(spec.min_height for spec in specs)
    return max(spec.min_width for spec in specs)


def _stacked_lengths(groups: list[RoomGroup], total_len: float, axis: str) -> list[float]:
    if not groups:
        return []

    if len(groups) == 1:
        return [round(max(0.05, total_len), 3)]

    mins = [max(MIN_SLOT, _stacked_axis_min(group, axis)) for group in groups]
    min_sum = sum(mins)

    if min_sum >= total_len - 1e-6:
        scale = total_len / max(1e-6, min_sum)
        lengths = [m * scale for m in mins]
    else:
        free_len = total_len - min_sum
        total_area = sum(max(0.1, group.total_area) for group in groups)
        lengths = [
            mins[i] + free_len * (max(0.1, groups[i].total_area) / max(0.1, total_area))
            for i in range(len(groups))
        ]

    rounded = [round(max(0.2, length), 3) for length in lengths]
    drift = round(total_len - sum(rounded), 3)
    rounded[-1] = round(max(0.2, rounded[-1] + drift), 3)
    return rounded


def _fill_groups_stacked(
    placed: list[PlacedRoom],
    groups: list[RoomGroup],
    rect: Rect,
    *,
    axis: str,
    prefer_vertical_attached: bool = False,
) -> None:
    """Deterministic strip fill for corridor-facing room sequences."""
    if not groups or rect.w < MIN_SLOT or rect.h < MIN_SLOT:
        return

    if len(groups) == 1:
        _place_group(placed, groups[0], rect, prefer_vertical_attached=prefer_vertical_attached)
        return

    if axis == "horizontal":
        _fill_groups_stacked_horizontal(placed, groups, rect, prefer_vertical_attached=prefer_vertical_attached)
        return

    _fill_groups_stacked_vertical(placed, groups, rect, prefer_vertical_attached=prefer_vertical_attached)


def _fill_groups_stacked_horizontal(
    placed: list[PlacedRoom],
    groups: list[RoomGroup],
    rect: Rect,
    *,
    prefer_vertical_attached: bool,
) -> None:
    lengths = _stacked_lengths(groups, rect.h, "horizontal")
    cursor = rect.y
    for idx, group in enumerate(groups):
        slot_h = round(rect.y + rect.h - cursor, 3) if idx == len(groups) - 1 else lengths[idx]
        if slot_h <= 0.05:
            continue
        slot = Rect(rect.x, cursor, rect.w, slot_h)
        _place_group(placed, group, slot, prefer_vertical_attached=prefer_vertical_attached)
        cursor = round(cursor + slot_h, 3)


def _fill_groups_stacked_vertical(
    placed: list[PlacedRoom],
    groups: list[RoomGroup],
    rect: Rect,
    *,
    prefer_vertical_attached: bool,
) -> None:
    lengths = _stacked_lengths(groups, rect.w, "vertical")
    cursor = rect.x
    for idx, group in enumerate(groups):
        slot_w = round(rect.x + rect.w - cursor, 3) if idx == len(groups) - 1 else lengths[idx]
        if slot_w <= 0.05:
            continue
        slot = Rect(cursor, rect.y, slot_w, rect.h)
        _place_group(placed, group, slot, prefer_vertical_attached=prefer_vertical_attached)
        cursor = round(cursor + slot_w, 3)


def _compact_band_depths(
    depth: float,
    social_frac: float,
    service_frac: float,
    *,
    has_intimate: bool,
) -> tuple[float, float, float, float]:
    hall_h = CORRIDOR_IDEAL_WIDTH if has_intimate else 0.0
    social_band = round(max(0.20, min(0.45, social_frac)) * depth, 3)
    service_band = round(max(0.12, min(0.30, service_frac)) * depth, 3)

    remaining = depth - social_band - service_band
    if remaining < hall_h + 2.0:
        hall_h = CORRIDOR_MIN_WIDTH if has_intimate else 0.0
    if remaining < hall_h + 1.5:
        hall_h = 0.0

    intimate_band = round(depth - social_band - service_band - hall_h, 3)
    intimate_band = max(intimate_band, MIN_SLOT)
    return social_band, service_band, hall_h, intimate_band


def _social_groups_for_spine(social_specs: list[RoomSpec], open_social: bool) -> list[RoomGroup]:
    groups = _social_groups_for_variation(social_specs, open_social)
    rank = {
        "living_room": 0,
        "dining_room": 1,
        "office": 2,
        "kitchen": 3,
        "balcony": 4,
        "garage": 5,
    }
    return sorted(groups, key=lambda g: (rank.get(g.primary.room_type, 99), g.primary.name))


def _service_groups_for_spine(service_specs: list[RoomSpec]) -> list[RoomGroup]:
    groups = sort_by_adjacency(build_room_groups(service_specs))
    rank = {
        "kitchen": 0,
        "laundry": 1,
        "storage": 2,
        "terrace": 3,
    }
    return sorted(groups, key=lambda g: (rank.get(g.primary.room_type, 99), g.primary.name))


def _intimate_groups_for_spine(intimate_specs: list[RoomSpec]) -> list[RoomGroup]:
    groups = sort_by_adjacency(build_room_groups(intimate_specs))
    groups = _prioritize_intimate_hall_access(groups)

    bedrooms = [group for group in groups if group.primary.room_type in ("bedroom", "suite")]
    bathrooms = [group for group in groups if _is_bathroom_type(group.primary.room_type)]
    others = [
        group
        for group in groups
        if group not in bedrooms and group not in bathrooms
    ]

    if not bathrooms or len(bedrooms) <= 1:
        return bedrooms + bathrooms + others

    split = max(1, len(bedrooms) // 2)
    return bedrooms[:split] + bathrooms + bedrooms[split:] + others


def _spine_column_widths(
    width: float,
    intimate_specs: list[RoomSpec],
    *,
    open_social: bool,
) -> tuple[float, float, float] | None:
    hall_col_w = 1.05 if open_social else 1.00
    hall_col_w = min(1.20, max(CORRIDOR_MIN_WIDTH, hall_col_w))

    intimate_min_w = max(SPINE_INTIMATE_MIN_WIDTH, _standard_intimate_min_width(intimate_specs))
    intimate_target = max(intimate_min_w, width * (0.45 if open_social else 0.43))

    social_w = width - hall_col_w - intimate_target
    if social_w < SPINE_SOCIAL_MIN_WIDTH:
        intimate_target = max(intimate_min_w, width - hall_col_w - SPINE_SOCIAL_MIN_WIDTH)
        social_w = width - hall_col_w - intimate_target

    if social_w < SPINE_SOCIAL_MIN_WIDTH:
        hall_col_w = max(CORRIDOR_MIN_WIDTH, width - intimate_target - SPINE_SOCIAL_MIN_WIDTH)
        hall_col_w = min(1.20, hall_col_w)
        social_w = width - hall_col_w - intimate_target

    if social_w < SPINE_SOCIAL_MIN_WIDTH or intimate_target < intimate_min_w - 1e-3:
        return None

    return round(social_w, 3), round(hall_col_w, 3), round(intimate_target, 3)


def _build_vertical_spine_hall(x: float, y: float, col_width: float, depth: float) -> PlacedRoom:
    hall_w_target = min(CORRIDOR_IDEAL_WIDTH, max(CORRIDOR_MIN_WIDTH, col_width))
    hall_w = min(col_width, max(0.75, snap_to_grid(hall_w_target)))
    hall_x = round(x + (col_width - hall_w) / 2, 3)
    return PlacedRoom(
        name=HALLWAY_NAME,
        room_type="hallway",
        x=hall_x,
        y=round(y, 3),
        width=round(hall_w, 3),
        height=round(max(0.05, depth), 3),
    )


def _spine_intimate_depth(
    intimate_specs: list[RoomSpec],
    intimate_groups: list[RoomGroup],
    intimate_width: float,
    total_depth: float,
) -> float:
    min_depth = sum(max(MIN_SLOT, _stacked_axis_min(group, "horizontal")) for group in intimate_groups)
    target_area = sum(spec.target_area for spec in intimate_specs)
    target_depth = target_area / max(0.2, intimate_width)

    desired_depth = max(min_depth, target_depth * 1.12)
    depth_cap = max(min_depth, total_depth * 0.88)
    return round(min(total_depth, max(MIN_SLOT, min(desired_depth, depth_cap))), 3)


def _place_residential_spine(specs: list[RoomSpec], ua: UsableArea) -> list[PlacedRoom]:
    """
    Side-corridor residential spine inspired by technical one-floor house plans.

    Layout:
      left strip   -> social/service stacked by depth
      middle strip -> vertical hallway spine
      right strip  -> intimate rooms stacked so every room touches the hallway
    """
    rooms: list[PlacedRoom] = []

    social_specs = [s for s in specs if s.zone == "social"]
    service_specs = [s for s in specs if s.zone == "service"]
    intimate_specs = [s for s in specs if s.zone == "intimate"]
    social_specs, service_specs, open_social = _prepare_open_social_specs(social_specs, service_specs)

    if not intimate_specs:
        return rooms

    widths = _spine_column_widths(ua.width, intimate_specs, open_social=open_social)
    if widths is None:
        return rooms

    social_w, hall_col_w, intimate_w = widths

    social_x = ua.x
    hall_x = round(social_x + social_w, 3)
    intimate_x = round(hall_x + hall_col_w, 3)

    social_groups = _social_groups_for_spine(social_specs, open_social)
    service_groups = _service_groups_for_spine(service_specs)

    if social_groups and service_groups:
        social_area = sum(group.total_area for group in social_groups)
        service_area = sum(group.total_area for group in service_groups)
        ratio = social_area / max(0.1, social_area + service_area)

        has_living = any(group.primary.room_type == "living_room" for group in social_groups)
        has_kitchen = any(group.primary.room_type == "kitchen" for group in service_groups)

        min_social_d = 3.20 if has_living else 2.40
        min_service_d = 2.40 if has_kitchen else 2.00

        social_d = ua.depth * ratio
        social_d = min(ua.depth - min_service_d, max(min_social_d, social_d))
        social_d = round(max(MIN_SLOT, social_d), 3)
        service_d = round(max(MIN_SLOT, ua.depth - social_d), 3)

        _fill_groups_stacked(
            rooms,
            social_groups,
            Rect(social_x, ua.y, social_w, social_d),
            axis="horizontal",
        )
        _fill_groups_stacked(
            rooms,
            service_groups,
            Rect(social_x, ua.y + social_d, social_w, service_d),
            axis="horizontal",
        )
    elif social_groups:
        _fill_groups_stacked(
            rooms,
            social_groups,
            Rect(social_x, ua.y, social_w, ua.depth),
            axis="horizontal",
        )
    elif service_groups:
        _fill_groups_stacked(
            rooms,
            service_groups,
            Rect(social_x, ua.y, social_w, ua.depth),
            axis="horizontal",
        )

    intimate_groups = _intimate_groups_for_spine(intimate_specs)
    intimate_depth = _spine_intimate_depth(intimate_specs, intimate_groups, intimate_w, ua.depth)
    intimate_y = round(ua.y + ua.depth - intimate_depth, 3)

    rooms.append(_build_vertical_spine_hall(hall_x, intimate_y, hall_col_w, intimate_depth))

    _fill_groups_stacked(
        rooms,
        intimate_groups,
        Rect(intimate_x, intimate_y, intimate_w, intimate_depth),
        axis="horizontal",
        prefer_vertical_attached=True,
    )

    return rooms


def _prepare_open_social_specs(
    social_specs: list[RoomSpec],
    service_specs: list[RoomSpec],
) -> tuple[list[RoomSpec], list[RoomSpec], bool]:
    """
    Promote kitchen to the social cluster when an open-plan nucleus is feasible.

    This mirrors common technical floor plans where living/dining/kitchen share
    a continuous social volume, while service support (laundry/storage) remains
    in a secondary strip.
    """
    has_living = any(spec.room_type == "living_room" for spec in social_specs)
    kitchen_idx = next((i for i, spec in enumerate(service_specs) if spec.room_type == "kitchen"), None)
    if not has_living or kitchen_idx is None:
        return social_specs, service_specs, False

    promoted_area = sum(spec.target_area for spec in social_specs) + service_specs[kitchen_idx].target_area
    if promoted_area < OPEN_PLAN_MIN_AREA * 0.90:
        return social_specs, service_specs, False

    social = list(social_specs)
    service = list(service_specs)
    kitchen = service.pop(kitchen_idx)
    social.append(kitchen)
    return social, service, True


def _prioritize_open_social_sequence(groups: list[RoomGroup]) -> list[RoomGroup]:
    """Keep social nucleus in a deterministic, integration-friendly order."""
    rank = {
        "garage": 0,
        "living_room": 1,
        "dining_room": 2,
        "kitchen": 3,
        "office": 4,
        "balcony": 5,
    }
    tagged: list[tuple[int, int, RoomGroup]] = []
    for idx, group in enumerate(groups):
        base = rank.get(group.primary.room_type)
        tagged.append((base if base is not None else 100 + idx, idx, group))
    tagged.sort(key=lambda item: (item[0], item[1]))
    return [item[2] for item in tagged]


def _social_groups_for_variation(social_specs: list[RoomSpec], open_social: bool) -> list[RoomGroup]:
    groups = sort_by_adjacency(build_room_groups(social_specs))
    groups = _prioritize_garage_front(groups)
    if open_social:
        groups = _prioritize_open_social_sequence(groups)
    return groups


def _furniture_fit_severe_fail(room: PlacedRoom) -> bool:
    req = FURNITURE_FIT_MIN.get(room.room_type)
    if req is None:
        return False
    short_req, long_req = req
    short_side = min(room.width, room.height)
    long_side = max(room.width, room.height)
    return short_side < short_req * 0.78 or long_side < long_req * 0.78


def _prioritize_garage_front(groups: list[RoomGroup]) -> list[RoomGroup]:
    """Keep garage first in social groups so it anchors the front zone."""
    garage_idx = next((i for i, g in enumerate(groups) if g.primary.room_type == "garage"), None)
    if garage_idx is None or garage_idx == 0:
        return groups
    return [groups[garage_idx]] + groups[:garage_idx] + groups[garage_idx + 1 :]


def _prioritize_intimate_hall_access(groups: list[RoomGroup]) -> list[RoomGroup]:
    """Prefer bedrooms/suites closer to hall; keep bathrooms in secondary line."""
    ranked: list[tuple[int, int, RoomGroup]] = []
    for idx, group in enumerate(groups):
        room_type = group.primary.room_type
        if room_type in ("bedroom", "suite"):
            priority = 0
        elif room_type in ("bathroom", "bathroom_suite", "bathroom_social", "bathroom_full"):
            priority = 2
        else:
            priority = 1
        ranked.append((priority, idx, group))

    ranked.sort(key=lambda item: (item[0], item[1]))
    return [item[2] for item in ranked]


def _total_min_area(specs: list[RoomSpec]) -> float:
    return sum(max(0.0, s.min_width * s.min_height) for s in specs)


def _prune_optional_specs(
    specs: list[RoomSpec],
    available_area: float,
    warnings: list[str],
) -> list[RoomSpec]:
    """
    Remove optional rooms when the requested program is physically infeasible.

    Priority keeps core residential usability and avoids generating ultra-thin rooms.
    """
    if not specs:
        return specs

    pruned = list(specs)
    removable_priority = ["balcony", "terrace", "storage", "office", "laundry", "dining_room"]
    budget = available_area * 0.98

    if _total_min_area(pruned) <= budget:
        return pruned

    for room_type in removable_priority:
        while _total_min_area(pruned) > budget:
            idx = next((i for i, spec in enumerate(pruned) if spec.room_type == room_type), None)
            if idx is None:
                break
            removed = pruned.pop(idx)
            warnings.append(
                f"{removed.name} removido para manter a planta funcional dentro dos recuos e dimensões mínimas"
            )

    return pruned


def _unusable_rooms(rooms: list[PlacedRoom]) -> list[PlacedRoom]:
    unusable: list[PlacedRoom] = []
    for room in rooms:
        if room.room_type in ("hallway", "corridor"):
            continue

        min_front = MIN_FRONT_DIMENSION.get(room.room_type, 0.0)
        min_area = MIN_AREAS.get(room.room_type, 0.0)

        # Recovery should trigger only for severe non-functional cases.
        front_ok = min_front <= 0 or min(room.width, room.height) >= min_front * 0.80
        area_ok = min_area <= 0 or room.area >= min_area * 0.70

        fit_ok = not _furniture_fit_severe_fail(room)

        if not (front_ok and area_ok and fit_ok):
            unusable.append(room)

    return unusable


def _count_specs_by_types(specs: list[RoomSpec], room_types: set[str]) -> int:
    return sum(1 for spec in specs if spec.room_type in room_types)


def _can_remove_recovery_spec(spec: RoomSpec, specs: list[RoomSpec]) -> bool:
    if spec.room_type in ("bedroom", "suite"):
        return _count_specs_by_types(specs, {"bedroom", "suite"}) > 1
    if spec.room_type == "bathroom":
        return _count_specs_by_types(specs, {"bathroom", "bathroom_full", "bathroom_social", "bathroom_suite"}) > 1
    return True


def _remove_linked_suite_bathroom(specs: list[RoomSpec], warnings: list[str]) -> None:
    suite_bath_idx = next((i for i, spec in enumerate(specs) if spec.room_type == "bathroom_suite"), None)
    if suite_bath_idx is None:
        return
    if _count_specs_by_types(specs, {"bathroom", "bathroom_full", "bathroom_social", "bathroom_suite"}) <= 1:
        return

    removed_bath = specs.pop(suite_bath_idx)
    warnings.append(f"{removed_bath.name} removido junto da suíte para manter coerência funcional")


def _drop_one_spec_for_recovery(specs: list[RoomSpec], warnings: list[str]) -> bool:
    """Remove one low-priority spec to recover functional dimensions."""
    if not specs:
        return False

    priority = ["balcony", "terrace", "storage", "office", "dining_room", "laundry", "bathroom", "bedroom", "suite"]

    for room_type in priority:
        for idx in range(len(specs) - 1, -1, -1):
            spec = specs[idx]
            if spec.room_type != room_type:
                continue

            if not _can_remove_recovery_spec(spec, specs):
                continue

            removed = specs.pop(idx)
            warnings.append(
                f"{removed.name} removido para evitar cômodo com dimensão impraticável no terreno informado"
            )

            if removed.room_type == "suite":
                _remove_linked_suite_bathroom(specs, warnings)

            return True

    return False

# ---------------------------------------------------------------------------
# Variation 1: Compact — linear horizontal bands
# ---------------------------------------------------------------------------

def _place_compact(specs: list[RoomSpec], ua: UsableArea, total_bedrooms: int) -> list[PlacedRoom]:
    """
    3-band layout from front (south) to back (north):
      Band A (front):  garage + social (living, dining, office, balcony)
      Band B (middle): kitchen + service (laundry, storage, terrace)
      Hall strip (0.90–1.10 m): separates service from intimate
      Band C (back):   bedrooms, suites, bathrooms

    Seção 2.3 — hall como articulador obrigatório quando há dormitórios.
    """
    if _should_use_residential_spine(specs, ua):
        spine_rooms = _place_residential_spine(specs, ua)
        if spine_rooms:
            return spine_rooms

    rooms: list[PlacedRoom] = []
    w = ua.width
    d = ua.depth

    social_specs = [s for s in specs if s.zone == "social"]
    service_specs = [s for s in specs if s.zone == "service"]
    intimate_specs = [s for s in specs if s.zone == "intimate"]
    social_specs, service_specs, open_social = _prepare_open_social_specs(social_specs, service_specs)

    total_area = sum(s.target_area for s in specs)
    if total_area <= 0:
        return rooms

    social_frac = sum(s.target_area for s in social_specs) / total_area if total_area else 0.35
    service_frac = sum(s.target_area for s in service_specs) / total_area if total_area else 0.20
    social_band, service_band, HALL_H, intimate_band = _compact_band_depths(
        d,
        social_frac,
        service_frac,
        has_intimate=bool(intimate_specs),
    )

    # Band A: social
    if social_specs:
        social_groups = _social_groups_for_variation(social_specs, open_social)
        _bsp_fill(rooms, social_groups, Rect(ua.x, ua.y, w, social_band))

    # Band B: service
    if service_specs:
        service_groups = sort_by_adjacency(build_room_groups(service_specs))
        _bsp_fill(rooms, service_groups, Rect(ua.x, ua.y + social_band, w, service_band))

    # Hall strip (always generated when there are bedrooms)
    corridor_y = ua.y + social_band + service_band
    if HALL_H > 0 and intimate_specs:
        rooms.append(_build_hall(ua.x, corridor_y, w, HALL_H, total_bedrooms))

    # Band C: intimate
    intimate_start = corridor_y + HALL_H
    if intimate_specs:
        intimate_groups = sort_by_adjacency(build_room_groups(intimate_specs))
        intimate_groups = _prioritize_intimate_hall_access(intimate_groups)
        _bsp_fill(
            rooms,
            intimate_groups,
            Rect(ua.x, intimate_start, w, intimate_band),
            split_axis="auto",
            prefer_vertical_attached=True,
        )

    return rooms


def _standard_intimate_min_width(intimate_specs: list[RoomSpec]) -> float:
    suite_bath_min_w = 0.0
    for spec in intimate_specs:
        if spec.room_type == "suite":
            sw, _ = get_room_min_dims("suite")
            bw, _ = get_room_min_dims("bathroom_suite")
            suite_bath_min_w = max(suite_bath_min_w, sw + bw)
            continue
        if spec.room_type == "bedroom":
            bedroom_w, _ = get_room_min_dims("bedroom")
            suite_bath_min_w = max(suite_bath_min_w, bedroom_w)
    return suite_bath_min_w


def _standard_column_widths(width: float, intimate_specs: list[RoomSpec], open_social: bool) -> tuple[float, float]:
    left_w = round(width * (0.50 if open_social else 0.45), 3)
    right_w = round(width - left_w, 3)

    suite_bath_min_w = _standard_intimate_min_width(intimate_specs)
    if suite_bath_min_w > right_w and suite_bath_min_w < width - 1.5:
        right_w = round(suite_bath_min_w + 0.15, 3)
        left_w = round(width - right_w, 3)

    return left_w, right_w


def _standard_vertical_depths(depth: float, has_service: bool, open_social: bool) -> tuple[float, float]:
    social_d = round(depth * (0.66 if open_social else 0.60), 3)
    service_d = round(depth - social_d, 3)
    if has_service and service_d < 2.00:
        service_d = 2.00
        social_d = round(max(MIN_SLOT, depth - service_d), 3)
    return social_d, service_d


# ---------------------------------------------------------------------------
# Variation 2: Standard — L-shape
# ---------------------------------------------------------------------------

def _place_standard(specs: list[RoomSpec], ua: UsableArea, total_bedrooms: int) -> list[PlacedRoom]:
    """
    L-shape layout (Seção 2.2 — separação de zonas):
      Left column (45% width):  social front (60% depth) + service back (40% depth)
      Right column (55% width): hall strip (1.10 m) at top + intimate zone

    Hall always separates the access point from the intimate zone.
    """
    if _should_use_residential_spine(specs, ua):
        spine_rooms = _place_residential_spine(specs, ua)
        if spine_rooms:
            return spine_rooms

    rooms: list[PlacedRoom] = []
    w = ua.width
    d = ua.depth

    social_specs = [s for s in specs if s.zone == "social"]
    service_specs = [s for s in specs if s.zone == "service"]
    intimate_specs = [s for s in specs if s.zone == "intimate"]
    social_specs, service_specs, open_social = _prepare_open_social_specs(social_specs, service_specs)

    left_w, right_w = _standard_column_widths(w, intimate_specs, open_social)

    # Left column: social (front 60%) + service (back 40%)
    social_d, service_d = _standard_vertical_depths(d, bool(service_specs), open_social)

    if social_specs:
        social_groups = _social_groups_for_variation(social_specs, open_social)
        _bsp_fill(rooms, social_groups, Rect(ua.x, ua.y, left_w, social_d))

    if service_specs:
        service_groups = sort_by_adjacency(build_room_groups(service_specs))
        _bsp_fill(rooms, service_groups, Rect(ua.x, ua.y + social_d, left_w, service_d))

    # Right column: hall strip at top + intimate zone
    HALL_H = CORRIDOR_IDEAL_WIDTH if intimate_specs else 0.0
    intimate_d = round(d * 0.70, 3)
    if intimate_d < HALL_H + 2.0:
        HALL_H = CORRIDOR_MIN_WIDTH if intimate_specs else 0.0
    if intimate_d < HALL_H + 1.5:
        HALL_H = 0.0

    intimate_room_d = round(intimate_d - HALL_H, 3)
    intimate_room_d = max(intimate_room_d, MIN_SLOT)

    hall_x = round(ua.x + left_w, 3)
    if HALL_H > 0 and intimate_specs:
        rooms.append(_build_hall(hall_x, ua.y, right_w, HALL_H, total_bedrooms))

    intimate_start_y = ua.y + HALL_H
    if intimate_specs:
        intimate_groups = sort_by_adjacency(build_room_groups(intimate_specs))
        intimate_groups = _prioritize_intimate_hall_access(intimate_groups)
        _bsp_fill(
            rooms,
            intimate_groups,
            Rect(hall_x, intimate_start_y, right_w, intimate_room_d),
            split_axis="auto",
            prefer_vertical_attached=True,
        )

    return rooms


# ---------------------------------------------------------------------------
# Variation 3: Spacious — true 3-zone layout
# ---------------------------------------------------------------------------

def _place_spacious(specs: list[RoomSpec], ua: UsableArea, total_bedrooms: int) -> list[PlacedRoom]:
    """
    True 3-zone layout (Seções 2.1, 4.1):
      Front zone  (30% depth): social rooms — Norte/Leste ideal
      Center zone (50% depth): hall (1.10 m full-width) + intimate + service side
      Rear zone   (20% depth): overflow service if needed

    Hall is always full-width at the center band entry, maximizing room access
    and enabling cross-ventilation across the plan (Seção 6.3).
    """
    if _should_use_residential_spine(specs, ua):
        spine_rooms = _place_residential_spine(specs, ua)
        if spine_rooms:
            return spine_rooms

    rooms: list[PlacedRoom] = []
    w = ua.width
    d = ua.depth

    HALL_H = CORRIDOR_IDEAL_WIDTH  # 1.10 m full-width corridor

    social_specs = [s for s in specs if s.zone == "social"]
    service_specs = [s for s in specs if s.zone == "service"]
    intimate_specs = [s for s in specs if s.zone == "intimate"]
    social_specs, service_specs, open_social = _prepare_open_social_specs(social_specs, service_specs)

    total_area = sum(s.target_area for s in specs)
    social_area = sum(s.target_area for s in social_specs)
    social_frac = (social_area / total_area) if total_area > 0 else 0.33
    target_social_frac = social_frac + (0.04 if open_social else 0.0)
    social_d = round(max(0.28, min(0.45, target_social_frac)) * d, 3)
    center_d = round(max(MIN_SLOT, d - social_d), 3)

    # Front: social
    if social_specs and social_d > MIN_SLOT:
        social_groups = _social_groups_for_variation(social_specs, open_social)
        _bsp_fill(rooms, social_groups, Rect(ua.x, ua.y, w, social_d))

    # Hall — full width
    hall_y = round(ua.y + social_d, 3)
    if intimate_specs:
        rooms.append(_build_hall(ua.x, hall_y, w, HALL_H, total_bedrooms))

    # Center band after hall: intimate (left 65%) + service (right 35%)
    center_start = round(hall_y + HALL_H, 3)
    intimate_d = round(center_d - HALL_H, 3)
    intimate_d = max(intimate_d, MIN_SLOT)

    service_col_w = 0.0
    if service_specs:
        service_col_w = round(w * (0.30 if open_social else 0.35), 3)
    intimate_col_w = round(w - service_col_w, 3)

    if intimate_specs and intimate_d > MIN_SLOT:
        intimate_groups = sort_by_adjacency(build_room_groups(intimate_specs))
        intimate_groups = _prioritize_intimate_hall_access(intimate_groups)
        _bsp_fill(
            rooms,
            intimate_groups,
            Rect(ua.x, center_start, intimate_col_w, intimate_d),
            split_axis="auto",
            prefer_vertical_attached=True,
        )

    # Service in right column of center band
    if service_specs and intimate_d > MIN_SLOT and service_col_w > MIN_SLOT:
        service_center_x = round(ua.x + intimate_col_w, 3)
        service_groups = sort_by_adjacency(build_room_groups(service_specs))
        _bsp_fill(
            rooms,
            service_groups,
            Rect(service_center_x, center_start, service_col_w, intimate_d),
        )

    return rooms


# ---------------------------------------------------------------------------
# Public interface
# ---------------------------------------------------------------------------

PLACERS = {
    "compact": _place_compact,
    "standard": _place_standard,
    "spacious": _place_spacious,
}


def place_rooms(
    house_input,
    usable_area: UsableArea,
    variation: str,
) -> tuple[list[PlacedRoom], list[str]]:
    """
    Place rooms for the given variation.
    Returns (placed_rooms, warnings).
    """
    warnings: list[str] = []
    specs = build_room_specs(house_input, variation)
    specs = _prune_optional_specs(specs, usable_area.area, warnings)

    total_needed = sum(s.target_area for s in specs)
    available = usable_area.area

    if total_needed > available * 1.05:
        warnings.append(
            f"Área necessária ({total_needed:.1f}m²) supera a área edificável ({available:.1f}m²). "
            "Os cômodos serão reduzidos automaticamente."
        )
        factor = (available * 0.95) / total_needed
        for s in specs:
            min_w, min_h = get_room_min_dims(s.room_type)
            s.target_area = max(min_w * min_h, s.target_area * factor)

    placer = PLACERS[variation]
    def current_bedrooms(spec_list: list[RoomSpec]) -> int:
        return sum(1 for spec in spec_list if spec.room_type in ("bedroom", "suite"))

    attempts = 0
    while True:
        placed = placer(specs, usable_area, current_bedrooms(specs))
        bad_rooms = _unusable_rooms(placed)
        if not bad_rooms:
            break

        attempts += 1
        if attempts >= 8 or not _drop_one_spec_for_recovery(specs, warnings):
            warnings.append(
                "Programa arquitetônico excede o lote; parte dos cômodos permanece abaixo do ideal funcional"
            )
            break

    # Deduplicate (corridor may appear once)
    seen: set[tuple[str, str]] = set()
    deduped: list[PlacedRoom] = []
    for r in placed:
        key = (r.name, r.room_type)
        if key not in seen:
            seen.add(key)
            deduped.append(r)

    return deduped, warnings
