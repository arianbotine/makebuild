"""
Política de portas: constantes, tipos de porta, classificadores e regras de pontuação.

Define quais pares de cômodos merecem portas, quais são proibidos e o peso
de cada ligação — consumido pelo algoritmo de árvore geradora em tree.py.
"""

from __future__ import annotations

from dataclasses import dataclass
from engine.room_placer import PlacedRoom
from engine.plan_geometry import PlacedElement, WallSide, RoomContact, ExternalWall
from rules.adjacency import get_adjacency_score

# ---------------------------------------------------------------------------
# Door configuration
# ---------------------------------------------------------------------------

DOOR_WIDTHS: dict[str, float] = {
    "bathroom": 0.70,
    "bathroom_suite": 0.70,
    "bedroom": 0.80,
    "suite": 0.80,
    "hallway": 0.90,
    "default": 0.90,
}

OPEN_PLAN_PAIRS: set[frozenset[str]] = {
    frozenset(("living_room", "dining_room")),
    frozenset(("living_room", "kitchen")),
    frozenset(("dining_room", "kitchen")),
}

PRIVATE_ROOM_TYPES: set[str] = {"bedroom", "suite", "bathroom", "bathroom_suite"}
SERVICE_ROOM_TYPES: set[str] = {"kitchen", "laundry", "storage", "terrace"}
CIRCULATION_CORE_TYPES: set[str] = {"hallway", "living_room", "dining_room"}
CIRCULATION_SUPPORT_TYPES: set[str] = {"kitchen", "office", "garage"}
DISTRIBUTION_ROOM_TYPES: set[str] = {"hallway", "corridor", "living_room", "dining_room"}

MEDIATED_LINK_EXCEPTIONS: set[frozenset[str]] = {
    frozenset(("suite", "bathroom_suite")),
    frozenset(("kitchen", "laundry")),
    frozenset(("kitchen", "storage")),
    frozenset(("laundry", "storage")),
    frozenset(("kitchen", "terrace")),
    frozenset(("laundry", "terrace")),
    frozenset(("garage", "laundry")),
}

DOOR_PAIR_BONUSES: dict[frozenset[str], float] = {
    frozenset(("kitchen", "laundry")): 10.0,
    frozenset(("garage", "living_room")): 10.0,
    frozenset(("garage", "hallway")): 10.0,
    frozenset(("office", "living_room")): 8.0,
    frozenset(("office", "hallway")): 8.0,
    frozenset(("bathroom", "hallway")): 22.0,
    frozenset(("bathroom", "living_room")): 2.0,
    frozenset(("bathroom", "dining_room")): 2.0,
}


# ---------------------------------------------------------------------------
# Internal data structures
# ---------------------------------------------------------------------------

@dataclass
class DoorLink:
    a: str
    b: str


@dataclass
class DoorCandidate:
    a: str
    b: str
    contact_from_a: RoomContact
    subtype: str
    score: float


# ---------------------------------------------------------------------------
# Type helpers
# ---------------------------------------------------------------------------

def _door_width_for(room_type: str) -> float:
    return DOOR_WIDTHS.get(room_type, DOOR_WIDTHS["default"])


def _door_subtype(type_a: str, type_b: str) -> str:
    if frozenset((type_a, type_b)) in OPEN_PLAN_PAIRS:
        return "open_passage"
    return "swing_single"


def _is_private_type(room_type: str) -> bool:
    return room_type in PRIVATE_ROOM_TYPES


def _is_bathroom_type(room_type: str) -> bool:
    return room_type in ("bathroom", "bathroom_suite")


def _is_service_type(room_type: str) -> bool:
    return room_type in SERVICE_ROOM_TYPES


def _is_core_type(room_type: str) -> bool:
    return room_type in CIRCULATION_CORE_TYPES


def _is_distribution_type(room_type: str) -> bool:
    return room_type in DISTRIBUTION_ROOM_TYPES


def _is_transit_type(room_type: str) -> bool:
    return room_type in CIRCULATION_CORE_TYPES or room_type in CIRCULATION_SUPPORT_TYPES


# ---------------------------------------------------------------------------
# Door scoring and placement policy
# ---------------------------------------------------------------------------

def _door_score(a: PlacedRoom, b: PlacedRoom, contact: RoomContact) -> float:
    score = contact.length
    score += 2.0 * get_adjacency_score(a.room_type, b.room_type)

    if a.room_type == "hallway" or b.room_type == "hallway":
        score += 35.0

    if frozenset((a.room_type, b.room_type)) in OPEN_PLAN_PAIRS:
        score += 12.0

    if a.room_type in ("bedroom", "suite") and b.room_type in ("kitchen", "laundry"):
        score -= 4.0
    if b.room_type in ("bedroom", "suite") and a.room_type in ("kitchen", "laundry"):
        score -= 4.0

    return score


def _room_order_for_doors(rooms: list[PlacedRoom]) -> list[PlacedRoom]:
    def prio(room: PlacedRoom) -> tuple[int, str]:
        if room.room_type == "hallway":
            return (0, room.name)
        if room.room_type in ("living_room", "dining_room", "kitchen"):
            return (1, room.name)
        if room.room_type in ("bedroom", "suite", "bathroom", "bathroom_suite"):
            return (2, room.name)
        return (3, room.name)

    return sorted(rooms, key=prio)


def _suite_policy_override(pair: frozenset[str], strict: bool) -> tuple[bool, float | None]:
    if pair == frozenset(("suite", "bathroom_suite")):
        return True, 160.0
    if "bathroom_suite" in pair:
        return True, None
    return False, 0.0


def _base_policy_bonus(pair: frozenset[str], type_a: str, type_b: str) -> float:
    bonus = DOOR_PAIR_BONUSES.get(pair, 0.0)

    if "hallway" in pair:
        bonus += 45.0
    if pair in OPEN_PLAN_PAIRS:
        bonus += 16.0
    if _is_core_type(type_a) != _is_core_type(type_b):
        bonus += 8.0
    if _is_transit_type(type_a) != _is_transit_type(type_b):
        bonus += 4.0

    return bonus


def _strict_or_penalty(strict: bool, penalty: float) -> float | None:
    return None if strict else penalty


def _penalty_for_unmediated_pair(
    pair: frozenset[str],
    type_a: str,
    type_b: str,
    strict: bool,
) -> float | None:
    if pair in OPEN_PLAN_PAIRS or pair in MEDIATED_LINK_EXCEPTIONS:
        return 0.0

    if _is_distribution_type(type_a) or _is_distribution_type(type_b):
        return 0.0

    if _is_service_type(type_a) and _is_service_type(type_b):
        return -4.0

    return _strict_or_penalty(strict, -95.0)


def _penalty_for_bathroom_private(pair: frozenset[str], strict: bool) -> float | None:
    if "bathroom" in pair and ("bedroom" in pair or "suite" in pair):
        return _strict_or_penalty(strict, -48.0)
    return 0.0


def _penalty_for_garage_private(pair: frozenset[str], strict: bool) -> float | None:
    if "garage" in pair and ("bedroom" in pair or "suite" in pair):
        return _strict_or_penalty(strict, -26.0)
    return 0.0


def _penalty_for_private_pair(type_a: str, type_b: str, strict: bool) -> float | None:
    if _is_private_type(type_a) and _is_private_type(type_b):
        return _strict_or_penalty(strict, -35.0)
    return 0.0


def _penalty_for_service_private(type_a: str, type_b: str, strict: bool) -> float | None:
    if (
        (_is_service_type(type_a) and _is_private_type(type_b))
        or (_is_service_type(type_b) and _is_private_type(type_a))
    ):
        return _strict_or_penalty(strict, -18.0)
    return 0.0


def _policy_penalty(pair: frozenset[str], type_a: str, type_b: str, strict: bool) -> float | None:
    checks = (
        _penalty_for_bathroom_private(pair, strict),
        _penalty_for_garage_private(pair, strict),
        _penalty_for_private_pair(type_a, type_b, strict),
        _penalty_for_service_private(type_a, type_b, strict),
        _penalty_for_unmediated_pair(pair, type_a, type_b, strict),
    )
    total = 0.0
    for value in checks:
        if value is None:
            return None
        total += value
    return total


def _door_policy_bonus(type_a: str, type_b: str, *, strict: bool) -> float | None:
    pair = frozenset((type_a, type_b))
    has_override, override_value = _suite_policy_override(pair, strict)
    if has_override:
        return override_value

    bonus = _base_policy_bonus(pair, type_a, type_b)
    penalty = _policy_penalty(pair, type_a, type_b, strict)
    if penalty is None:
        return None

    return bonus + penalty


