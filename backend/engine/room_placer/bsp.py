"""
Helpers de BSP e posicionamento de grupos.

Divide retângulos, enforça proporções por tipo de cômodo e posiciona
grupos suíte+banheiro em subespaços. Inclui o construtor de hall de circulação.
"""

from __future__ import annotations
import math

from rules.room_sizes import get_ideal_ratio, snap_to_grid, MIN_AREAS, get_room_min_dims, MODULAR_GRID
from rules.setbacks import WALL_THICKNESS, CORRIDOR_MIN_WIDTH, CORRIDOR_IDEAL_WIDTH
from engine.room_specs import RoomSpec, RoomGroup
from engine.room_placer.types import PlacedRoom, Rect, GroupSplit

MIN_SLOT: float = WALL_THICKNESS * 2 + 0.3
HALLWAY_NAME = "Circulação"


def _snap_down_to_grid(value: float, cap: float) -> float:
    """Snap value to grid without exceeding cap."""
    if cap <= 0:
        return 0.0

    capped = max(0.0, min(value, cap))
    snapped = math.floor(capped / MODULAR_GRID) * MODULAR_GRID
    if snapped <= 0.0:
        return round(capped, 3)
    return round(min(snapped, cap), 3)

def _split_index_by_area(groups: list[RoomGroup], total_area: float) -> int:
    target = total_area / 2.0
    cumulative = 0.0
    split_idx = 1

    for i, group in enumerate(groups):
        prev = cumulative
        cumulative += group.total_area
        if cumulative < target:
            continue
        closer_to_prev = i > 0 and abs(prev - target) < abs(cumulative - target)
        split_idx = i if closer_to_prev else i + 1
        break

    return max(1, min(split_idx, len(groups) - 1))


def _bsp_child_rects(rect: Rect, ratio: float, split_axis: str) -> tuple[Rect, Rect]:
    use_vertical = split_axis == "vertical" or (split_axis == "auto" and rect.w >= rect.h)

    if use_vertical:
        split_w = round(max(MIN_SLOT, min(rect.w - MIN_SLOT, rect.w * ratio)), 3)
        left = Rect(rect.x, rect.y, split_w, rect.h)
        right = Rect(rect.x + split_w, rect.y, rect.w - split_w, rect.h)
        return left, right

    split_h = round(max(MIN_SLOT, min(rect.h - MIN_SLOT, rect.h * ratio)), 3)
    top = Rect(rect.x, rect.y, rect.w, split_h)
    bottom = Rect(rect.x, rect.y + split_h, rect.w, rect.h - split_h)
    return top, bottom


def _subset_requirements(groups: list[RoomGroup]) -> tuple[float, float, float]:
    """
    Return (min_small_side, min_large_side, min_area_sum) for a subset of groups.

    These values are used to score BSP splits and avoid creating very thin,
    non-functional slots for habitable rooms.
    """
    req_small = 0.0
    req_large = 0.0
    req_area = 0.0

    for group in groups:
        for spec in [group.primary, *group.attached]:
            small = min(spec.min_width, spec.min_height)
            large = max(spec.min_width, spec.min_height)
            req_small = max(req_small, small)
            req_large = max(req_large, large)
            req_area += max(spec.min_width * spec.min_height, MIN_AREAS.get(spec.room_type, 0.0))

    return req_small, req_large, req_area


def _ratio_delta(value: float, min_r: float, max_r: float) -> float:
    if value < min_r:
        return min_r - value
    if value > max_r:
        return value - max_r
    return 0.0


def _room_ratio_penalty(rect: Rect, room_type: str, weight: float) -> float:
    min_r, max_r = get_ideal_ratio(room_type)
    wh = rect.w / max(0.05, rect.h)
    hw = rect.h / max(0.05, rect.w)
    dev = min(_ratio_delta(wh, min_r, max_r), _ratio_delta(hw, min_r, max_r))
    return dev * weight


def _aspect_limit(primary_types: set[str], group_count: int) -> float:
    bathroom_types = {"bathroom", "bathroom_suite", "bathroom_social", "bathroom_full"}
    mostly_service = primary_types.issubset({
        "bathroom",
        "bathroom_suite",
        "bathroom_social",
        "bathroom_full",
        "laundry",
        "storage",
        "terrace",
        "balcony",
        "hallway",
        "corridor",
    })
    has_bathroom = any(rt in bathroom_types for rt in primary_types)

    if has_bathroom and group_count <= 2:
        limit = 2.3
    elif mostly_service:
        limit = 3.4
    else:
        limit = 3.2

    if group_count >= 3:
        limit += 0.8
    return limit


def _slot_penalty(rect: Rect, groups: list[RoomGroup]) -> float:
    if not groups:
        return 0.0

    req_small, req_large, req_area = _subset_requirements(groups)
    small_side = min(rect.w, rect.h)
    large_side = max(rect.w, rect.h)

    penalty = 0.0
    if small_side < req_small:
        penalty += (req_small - small_side) * 180.0
    if large_side < req_large:
        penalty += (req_large - large_side) * 150.0

    # If available area for this subset is too low, prefer other split options.
    target_area = req_area * (0.88 if len(groups) > 1 else 0.92)
    if rect.area < target_area:
        penalty += (target_area - rect.area) * 18.0

    # Keep aspect under control for habitable subsets.
    aspect = large_side / max(0.05, small_side)
    primary_types = {g.primary.room_type for g in groups}
    bathroom_types = {"bathroom", "bathroom_suite", "bathroom_social", "bathroom_full"}
    aspect_limit = _aspect_limit(primary_types, len(groups))
    if aspect > aspect_limit:
        penalty += (aspect - aspect_limit) * 10.0

    # Penalize room-type ratio deviation (orientation-agnostic) to reduce unusable strips.
    for group in groups:
        weight = 42.0 if group.primary.room_type in bathroom_types else 26.0
        penalty += _room_ratio_penalty(rect, group.primary.room_type, weight)

    return penalty


def _preferred_axes(split_axis: str, rect: Rect) -> tuple[str, str]:
    if split_axis == "vertical":
        return "vertical", "horizontal"
    if split_axis == "horizontal":
        return "horizontal", "vertical"
    return ("vertical", "horizontal") if rect.w >= rect.h else ("horizontal", "vertical")


def _candidate_ratios(base_ratio: float) -> list[float]:
    raw = [
        base_ratio,
        0.50,
        base_ratio - 0.10,
        base_ratio + 0.10,
        base_ratio - 0.18,
        base_ratio + 0.18,
    ]
    ratios: list[float] = []
    seen: set[float] = set()
    for value in raw:
        clamped = round(max(0.18, min(0.82, value)), 4)
        if clamped in seen:
            continue
        seen.add(clamped)
        ratios.append(clamped)
    return ratios


def _choose_split_rects(
    groups: list[RoomGroup],
    rect: Rect,
    split_idx: int,
    total_area: float,
    split_axis: str,
) -> tuple[Rect, Rect]:
    left_groups = groups[:split_idx]
    right_groups = groups[split_idx:]

    left_area = sum(g.total_area for g in left_groups)
    base_ratio = (left_area / total_area) if total_area > 0 else 0.5

    axes = _preferred_axes(split_axis, rect)
    ratios = _candidate_ratios(base_ratio)

    best: tuple[float, Rect, Rect] | None = None
    for axis_idx, axis in enumerate(axes):
        for ratio in ratios:
            left_rect, right_rect = _bsp_child_rects(rect, ratio, axis)

            penalty = 0.0
            penalty += _slot_penalty(left_rect, left_groups)
            penalty += _slot_penalty(right_rect, right_groups)

            # Preserve area intent while still prioritizing habitability.
            if rect.area > 0:
                realized = left_rect.area / rect.area
                penalty += abs(realized - base_ratio) * 10.0

            # Avoid corridor-like slices when not necessary.
            penalty += max(0.0, 0.90 - min(left_rect.w, left_rect.h)) * 60.0
            penalty += max(0.0, 0.90 - min(right_rect.w, right_rect.h)) * 60.0

            # Keep requested axis as preference, but not as a hard constraint.
            penalty += axis_idx * 0.35

            if best is None or penalty < best[0]:
                best = (penalty, left_rect, right_rect)

    if best is None:
        return _bsp_child_rects(rect, base_ratio, axes[0])
    return best[1], best[2]


def _bsp_fill(
    placed: list[PlacedRoom],
    groups: list[RoomGroup],
    rect: Rect,
    split_axis: str = "auto",
    prefer_vertical_attached: bool = False,
) -> None:
    """Recursively partition `rect` among `groups` using area-proportional BSP."""
    if not groups or rect.w < MIN_SLOT or rect.h < MIN_SLOT:
        return

    if len(groups) == 1:
        _place_group(placed, groups[0], rect, prefer_vertical_attached=prefer_vertical_attached)
        return

    total_area = sum(g.total_area for g in groups)
    if total_area <= 0:
        return

    split_idx = _split_index_by_area(groups, total_area)
    left_rect, right_rect = _choose_split_rects(groups, rect, split_idx, total_area, split_axis)
    _bsp_fill(placed, groups[:split_idx], left_rect, split_axis=split_axis, prefer_vertical_attached=prefer_vertical_attached)
    _bsp_fill(placed, groups[split_idx:], right_rect, split_axis=split_axis, prefer_vertical_attached=prefer_vertical_attached)


# ---------------------------------------------------------------------------
# Place a room group (primary + optional en-suite)
# ---------------------------------------------------------------------------

def _proportion_penalty(room_type: str, width: float, height: float) -> float:
    """Penaliza proporção fora da faixa da Tabela 8.1."""
    if width <= 0 or height <= 0:
        return 1000.0
    ratio = width / height
    min_r, max_r = get_ideal_ratio(room_type)
    if ratio < min_r:
        return (min_r - ratio) * 2.0
    if ratio > max_r:
        return (ratio - max_r) * 2.0
    return 0.0


def _enforce_proportion(room_type: str, rect: Rect) -> Rect:
    """
    Ajusta as dimensões do rect para que a proporção w/h fique dentro de IDEAL_RATIOS.
    Preserva a área original tanto quanto possível e encaixa no grid modular.
    """
    w, h = rect.w, rect.h
    if w <= 0 or h <= 0:
        return rect

    min_r, max_r = get_ideal_ratio(room_type)
    ratio = w / h
    area = w * h
    min_a = MIN_AREAS.get(room_type, 0)

    if ratio < min_r:
        # Muito estreito — alargar ou reduzir altura
        # Prefere reduzir altura (manter largura)
        new_h = w / min_r
        new_w = w
        if new_w * new_h < max(min_a, area * 0.85):
            # Alternativa: alargar
            new_w = h * min_r
            new_h = h
        w, h = new_w, new_h
    elif ratio > max_r:
        # Muito largo — alargar altura ou reduzir largura
        new_w = h * max_r
        new_h = h
        if new_w * new_h < max(min_a, area * 0.85):
            new_h = w / max_r
            new_w = w
        w, h = new_w, new_h

    # Snap to modular grid, garantindo mínimos absolutos
    min_w, min_h = get_room_min_dims(room_type)
    w = max(min_w, snap_to_grid(w))
    h = max(min_h, snap_to_grid(h))

    return Rect(rect.x, rect.y, w, h)


def _vertical_split_candidate(primary: RoomSpec, bathroom: RoomSpec, rect: Rect, bath_ratio: float) -> GroupSplit | None:
    if rect.h < max(primary.min_height, bathroom.min_height):
        return None

    max_bath_w = rect.w - primary.min_width
    if max_bath_w <= MIN_SLOT:
        return None

    bath_w = round(max(bathroom.min_width, rect.w * bath_ratio), 3)
    bath_w = min(bath_w, max_bath_w)
    if bath_w < max(MIN_SLOT, bathroom.min_width):
        return None

    primary_rect = Rect(rect.x, rect.y, round(rect.w - bath_w, 3), rect.h)
    attached_rect = Rect(round(rect.x + primary_rect.w, 3), rect.y, bath_w, rect.h)
    if primary_rect.w < primary.min_width:
        return None

    penalty = _proportion_penalty(primary.room_type, primary_rect.w, primary_rect.h)
    penalty += _proportion_penalty(bathroom.room_type, attached_rect.w, attached_rect.h)
    return GroupSplit(primary_rect=primary_rect, attached_rect=attached_rect, penalty=penalty)


def _horizontal_split_candidate(primary: RoomSpec, bathroom: RoomSpec, rect: Rect, bath_ratio: float) -> GroupSplit | None:
    if rect.w < max(primary.min_width, bathroom.min_width):
        return None

    max_bath_h = rect.h - primary.min_height
    if max_bath_h <= MIN_SLOT:
        return None

    bath_h = round(max(bathroom.min_height, rect.h * bath_ratio), 3)
    bath_h = min(bath_h, max_bath_h)
    if bath_h < max(MIN_SLOT, bathroom.min_height):
        return None

    primary_rect = Rect(rect.x, rect.y, rect.w, round(rect.h - bath_h, 3))
    attached_rect = Rect(rect.x, round(rect.y + primary_rect.h, 3), rect.w, bath_h)
    if primary_rect.h < primary.min_height:
        return None

    penalty = _proportion_penalty(primary.room_type, primary_rect.w, primary_rect.h)
    penalty += _proportion_penalty(bathroom.room_type, attached_rect.w, attached_rect.h)
    return GroupSplit(primary_rect=primary_rect, attached_rect=attached_rect, penalty=penalty)


def _fallback_group_split(primary: RoomSpec, bathroom: RoomSpec, rect: Rect) -> GroupSplit:
    """Best-effort orthogonal split when ideal candidates are not feasible."""
    if rect.w >= rect.h:
        bath_w = min(max(MIN_SLOT, bathroom.min_width), max(MIN_SLOT, rect.w - MIN_SLOT))
        primary_rect = Rect(rect.x, rect.y, round(max(MIN_SLOT, rect.w - bath_w), 3), rect.h)
        attached_rect = Rect(round(rect.x + primary_rect.w, 3), rect.y, round(bath_w, 3), rect.h)
    else:
        bath_h = min(max(MIN_SLOT, bathroom.min_height), max(MIN_SLOT, rect.h - MIN_SLOT))
        primary_rect = Rect(rect.x, rect.y, rect.w, round(max(MIN_SLOT, rect.h - bath_h), 3))
        attached_rect = Rect(rect.x, round(rect.y + primary_rect.h, 3), rect.w, round(bath_h, 3))

    penalty = _proportion_penalty(primary.room_type, primary_rect.w, primary_rect.h)
    penalty += _proportion_penalty(bathroom.room_type, attached_rect.w, attached_rect.h)
    return GroupSplit(primary_rect=primary_rect, attached_rect=attached_rect, penalty=penalty)


def _place_group(
    placed: list[PlacedRoom],
    group: RoomGroup,
    rect: Rect,
    prefer_vertical_attached: bool = False,
) -> None:
    """Place a RoomGroup within `rect`."""
    if not group.attached:
        _fit_room(placed, group.primary, rect)
        return

    primary = group.primary
    bathroom = group.attached[0]
    total = primary.target_area + bathroom.target_area
    bath_ratio = bathroom.target_area / total if total > 0 else 0.28
    bath_ratio = min(bath_ratio * 1.25, 0.40)

    candidates: list[GroupSplit] = []
    vertical = _vertical_split_candidate(primary, bathroom, rect, bath_ratio)
    horizontal = _horizontal_split_candidate(primary, bathroom, rect, bath_ratio)
    if vertical:
        if prefer_vertical_attached:
            vertical.penalty -= 0.20
        candidates.append(vertical)
    if horizontal:
        candidates.append(horizontal)

    if not candidates:
        fallback = _fallback_group_split(primary, bathroom, rect)
        _fit_room(placed, primary, fallback.primary_rect)
        _fit_room(placed, bathroom, fallback.attached_rect)
        return

    chosen = min(candidates, key=lambda c: c.penalty)
    _fit_room(placed, primary, chosen.primary_rect)
    _fit_room(placed, bathroom, chosen.attached_rect)

    for extra in group.attached[1:]:
        _fit_room(placed, extra, rect)


def _fit_room(placed: list[PlacedRoom], spec: RoomSpec, rect: Rect) -> None:
    """Place a single room fully covering its BSP slot to preserve contiguity."""
    # Keep exact BSP slot coverage so rooms remain physically connected.
    room_x = round(rect.x, 3)
    room_y = round(rect.y, 3)
    room_w = round(max(0.05, rect.w), 3)
    room_h = round(max(0.05, rect.h), 3)

    placed.append(PlacedRoom(
        name=spec.name,
        room_type=spec.room_type,
        x=round(room_x, 3),
        y=round(room_y, 3),
        width=round(room_w, 3),
        height=round(room_h, 3),
    ))


# ---------------------------------------------------------------------------
# Hall builder (Seção 2.3)
# ---------------------------------------------------------------------------

def _build_hall(
    x: float, y: float, width: float, height: float, total_bedrooms: int
) -> PlacedRoom:
    """
    Cria o corredor principal de distribuição.
    Largura clamped entre CORRIDOR_MIN_WIDTH (0.90 m) e CORRIDOR_IDEAL_WIDTH (1.10 m).
    Para ≥ 3 dormitórios, limita o comprimento a 6.0 m (Seção 2.3).
    """
    available_w = max(0.05, width)
    available_h = max(0.05, height)

    # Width of the corridor (the narrower dimension)
    narrow_cap = min(available_w, available_h)
    if narrow_cap >= CORRIDOR_MIN_WIDTH:
        hall_narrow_target = min(CORRIDOR_IDEAL_WIDTH, narrow_cap)
    else:
        hall_narrow_target = narrow_cap
    hall_narrow = _snap_down_to_grid(hall_narrow_target, narrow_cap)
    if hall_narrow <= 0:
        hall_narrow = round(narrow_cap, 3)

    if width <= height:
        # Vertical corridor
        hall_w = hall_narrow
        hall_h = available_h
        if available_w >= CORRIDOR_MIN_WIDTH:
            hall_w = max(hall_w, CORRIDOR_MIN_WIDTH)
    else:
        # Horizontal corridor
        hall_w = available_w
        hall_h = hall_narrow
        if available_h >= CORRIDOR_MIN_WIDTH:
            hall_h = max(hall_h, CORRIDOR_MIN_WIDTH)

    # Cap length at 6.0 m for ≥ 3 bedrooms (Seção 2.3).
    # Keep horizontal distribution halls uncut to avoid splitting internal connectivity.
    if total_bedrooms >= 3 and hall_h > hall_w:
        hall_h = min(hall_h, 6.0)

    hall_w = _snap_down_to_grid(hall_w, available_w)
    hall_h = _snap_down_to_grid(hall_h, available_h)
    if hall_w <= 0:
        hall_w = round(available_w, 3)
    if hall_h <= 0:
        hall_h = round(available_h, 3)

    hall_x = snap_to_grid(x)
    hall_y = snap_to_grid(y)
    hall_x = min(max(hall_x, x), x + max(0.0, width - hall_w))
    hall_y = min(max(hall_y, y), y + max(0.0, height - hall_h))

    return PlacedRoom(
        name=HALLWAY_NAME,
        room_type="hallway",
        x=round(hall_x, 3),
        y=round(hall_y, 3),
        width=round(hall_w, 3),
        height=round(hall_h, 3),
    )


