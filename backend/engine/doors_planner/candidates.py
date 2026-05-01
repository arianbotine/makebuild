"""
Coleta de candidatos a porta e posicionamento nas paredes.

Detecta contatos entre cômodos adjacentes, gera candidatos a porta
e posiciona cada porta na parede correta de acordo com as regras de largura.
"""

from __future__ import annotations
from collections import deque

from engine.room_placer import PlacedRoom
from engine.plan_geometry import (
    PlacedElement, RoomContact, ExternalWall, WallSide,
    _ElementIdGen, _wall_zone, _can_place, _try_place_on_walls,
    MIN_DOOR_CONTACT, EDGE_MARGIN,
)
from engine.doors_planner.policy import (
    DoorLink, DoorCandidate,
    DOOR_WIDTHS,
    _door_width_for, _door_subtype,
    _is_private_type, _is_bathroom_type, _is_service_type,
    _is_core_type, _is_distribution_type, _is_transit_type,
    _door_score, _room_order_for_doors, _door_policy_bonus,
)

# ---------------------------------------------------------------------------
# Candidate collection and merging
# ---------------------------------------------------------------------------

def _contact_between(
    room_name: str,
    other_name: str,
    contacts: dict[str, list[RoomContact]],
) -> RoomContact | None:
    for option in contacts.get(room_name, []):
        if option.other_room == other_name and option.length >= MIN_DOOR_CONTACT:
            return option
    return None


def _preferred_anchor_pair(a: PlacedRoom, b: PlacedRoom) -> tuple[PlacedRoom, PlacedRoom]:
    pair = frozenset((a.room_type, b.room_type))
    if pair == frozenset(("suite", "bathroom_suite")):
        return (a, b) if a.room_type == "suite" else (b, a)

    if a.room_type in ("hallway", "corridor") and b.room_type not in ("hallway", "corridor"):
        return b, a
    if b.room_type in ("hallway", "corridor") and a.room_type not in ("hallway", "corridor"):
        return a, b

    if _is_distribution_type(a.room_type) and not _is_distribution_type(b.room_type):
        return b, a
    if _is_distribution_type(b.room_type) and not _is_distribution_type(a.room_type):
        return a, b

    if _is_bathroom_type(a.room_type) and not _is_bathroom_type(b.room_type):
        return b, a
    if _is_bathroom_type(b.room_type) and not _is_bathroom_type(a.room_type):
        return a, b

    if _is_core_type(a.room_type) and not _is_core_type(b.room_type):
        return a, b
    if _is_core_type(b.room_type) and not _is_core_type(a.room_type):
        return b, a

    return (a, b) if _door_width_for(a.room_type) >= _door_width_for(b.room_type) else (b, a)


def _collect_door_candidates(
    rooms: list[PlacedRoom],
    room_by_name: dict[str, PlacedRoom],
    contacts: dict[str, list[RoomContact]],
    *,
    strict: bool,
) -> list[DoorCandidate]:
    candidates: list[DoorCandidate] = []
    seen_pairs: set[tuple[str, str]] = set()

    for room in rooms:
        for raw_contact in contacts.get(room.name, []):
            other = room_by_name.get(raw_contact.other_room)
            if other is None:
                continue

            pair = tuple(sorted((room.name, other.name)))
            if pair in seen_pairs:
                continue
            seen_pairs.add(pair)

            anchor, target = _preferred_anchor_pair(room, other)
            anchor_contact = _contact_between(anchor.name, target.name, contacts)
            if anchor_contact is None:
                continue

            pair_types = frozenset((anchor.room_type, target.room_type))
            eff_margin_check = EDGE_MARGIN
            if pair_types == frozenset(("suite", "bathroom_suite")) or "hallway" in pair_types or "corridor" in pair_types:
                eff_margin_check = 0.05
            min_door_w = _door_width_for(anchor.room_type)
            if anchor_contact.length < min_door_w + 2 * eff_margin_check - 0.02:
                continue

            policy_bonus = _door_policy_bonus(anchor.room_type, target.room_type, strict=strict)
            if policy_bonus is None:
                continue

            score = _door_score(anchor, target, anchor_contact) + policy_bonus
            candidates.append(DoorCandidate(
                a=anchor.name,
                b=target.name,
                contact_from_a=anchor_contact,
                subtype=_door_subtype(anchor.room_type, target.room_type),
                score=score,
            ))

    candidates.sort(key=lambda item: item.score, reverse=True)
    return candidates


def _merge_candidate_lists(*candidate_lists: list[DoorCandidate]) -> list[DoorCandidate]:
    best_by_pair: dict[tuple[str, str], DoorCandidate] = {}
    for candidates in candidate_lists:
        for candidate in candidates:
            pair = tuple(sorted((candidate.a, candidate.b)))
            existing = best_by_pair.get(pair)
            if existing is None or candidate.score > existing.score:
                best_by_pair[pair] = candidate

    merged = list(best_by_pair.values())
    merged.sort(key=lambda item: item.score, reverse=True)
    return merged


# ---------------------------------------------------------------------------
# Degree limits and connectivity
# ---------------------------------------------------------------------------

def _max_internal_degree(room_type: str) -> int:
    if room_type == "hallway":
        return 8
    if room_type in ("living_room", "dining_room"):
        return 5
    if room_type in ("kitchen", "garage", "office"):
        return 4 if room_type == "kitchen" else 3
    if room_type == "suite":
        return 2
    if room_type in ("bedroom", "bathroom", "bathroom_suite"):
        return 1
    return 2


def _can_use_candidate(
    candidate: DoorCandidate,
    room_by_name: dict[str, PlacedRoom],
    room_degree: dict[str, int],
    *,
    enforce_degree_limits: bool,
) -> bool:
    if not enforce_degree_limits:
        return True

    room_a = room_by_name.get(candidate.a)
    room_b = room_by_name.get(candidate.b)
    if room_a is None or room_b is None:
        return False

    if room_degree.get(candidate.a, 0) >= _max_internal_degree(room_a.room_type):
        return False
    if room_degree.get(candidate.b, 0) >= _max_internal_degree(room_b.room_type):
        return False

    return True


def _build_link_graph(room_names: list[str], links: list[DoorLink]) -> dict[str, set[str]]:
    graph: dict[str, set[str]] = {name: set() for name in room_names}
    for lk in links:
        if lk.a in graph and lk.b in graph:
            graph[lk.a].add(lk.b)
            graph[lk.b].add(lk.a)
    return graph


def _collect_component(start: str, graph: dict[str, set[str]], seen: set[str]) -> set[str]:
    comp: set[str] = set()
    dq: deque[str] = deque([start])
    seen.add(start)

    while dq:
        cur = dq.popleft()
        comp.add(cur)
        for nxt in graph[cur]:
            if nxt in seen:
                continue
            seen.add(nxt)
            dq.append(nxt)

    return comp


def _components(room_names: list[str], links: list[DoorLink]) -> list[set[str]]:
    graph = _build_link_graph(room_names, links)
    seen: set[str] = set()
    comps: list[set[str]] = []

    for name in room_names:
        if name in seen:
            continue
        comps.append(_collect_component(name, graph, seen))

    return comps


def _connected_to_root(
    root_name: str,
    room_names: set[str],
    links: list[DoorLink],
) -> set[str]:
    if root_name not in room_names:
        return set()
    graph = _build_link_graph(sorted(room_names), links)
    if root_name not in graph:
        return set()
    return _collect_component(root_name, graph, set())


# ---------------------------------------------------------------------------
# Door placement on walls
# ---------------------------------------------------------------------------

def _door_on_contact(
    id_gen: _ElementIdGen,
    room: PlacedRoom,
    contact: RoomContact,
    subtype: str,
) -> PlacedElement:
    base_w = _door_width_for(room.room_type)

    effective_margin = 0.05 if room.room_type in ("hallway", "corridor") else EDGE_MARGIN
    if contact.length < base_w + 2 * EDGE_MARGIN - 0.02:
        effective_margin = min(effective_margin, 0.05)

    max_by_contact = max(0.45, contact.length - 0.02)
    if subtype == "open_passage":
        open_target = max(1.20, min(2.20, contact.length * 0.78))
        door_w = min(open_target, max(MIN_DOOR_CONTACT, contact.length - 2 * effective_margin), max_by_contact)
    else:
        door_w = min(base_w, max(MIN_DOOR_CONTACT, contact.length - 2 * effective_margin), max_by_contact)
    side = contact.side

    if side in ("north", "south"):
        mid = (contact.start + contact.end) / 2
        x = round(mid - door_w / 2, 3)
        y = round(room.y + room.height if side == "north" else room.y, 3)
    else:
        mid = (contact.start + contact.end) / 2
        x = round(room.x + room.width if side == "east" else room.x, 3)
        y = round(mid - door_w / 2, 3)

    opens_inward: bool | None = True
    if subtype == "open_passage":
        opens_inward = None
    elif room.room_type in ("bathroom", "bathroom_suite", "bathroom_full", "bathroom_social"):
        opens_inward = False

    return PlacedElement(
        id=id_gen.next("door"),
        category="door",
        subtype=subtype,
        room_name=room.name,
        x=x,
        y=y,
        width=round(door_w, 3),
        height=round(door_w, 3),
        wall=side,
        swing=None if subtype == "open_passage" else "ccw",
        opens_inward=opens_inward,
    )


def _door_on_external_wall(
    id_gen: _ElementIdGen,
    room: PlacedRoom,
    wall: ExternalWall,
    subtype: str,
) -> PlacedElement:
    is_garage_gate = subtype == "garage_gate"
    door_w = 2.40 if is_garage_gate else _door_width_for(room.room_type)
    door_w = min(door_w, max(0.75, wall.length - 2 * EDGE_MARGIN))

    if wall.side in ("north", "south"):
        mid = (wall.start + wall.end) / 2
        x = round(mid - door_w / 2, 3)
        y = round(room.y + room.height if wall.side == "north" else room.y, 3)
    else:
        mid = (wall.start + wall.end) / 2
        x = round(room.x + room.width if wall.side == "east" else room.x, 3)
        y = round(mid - door_w / 2, 3)

    return PlacedElement(
        id=id_gen.next("door"),
        category="door",
        subtype=subtype,
        room_name=room.name,
        x=x,
        y=y,
        width=round(door_w, 3),
        height=round(door_w, 3),
        wall=wall.side,
        swing="cw" if not is_garage_gate else None,
        opens_inward=False if is_garage_gate else True,
    )


