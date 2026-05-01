"""
Algoritmo de árvore geradora de portas.

Constrói a conectividade da planta usando um algoritmo de Prim modificado:
garante que todos os cômodos sejam acessíveis, respeita limites de grau por
tipo de cômodo e adiciona ligações obrigatórias de suíte/banheiro.
"""

from __future__ import annotations

from engine.room_placer import PlacedRoom
from engine.plan_geometry import (
    PlacedElement, RoomContact, ExternalWall, WallSide,
    _ElementIdGen, _wall_zone, _can_place,
    _try_place_on_walls, _try_place_center, _opposite,
)
from engine.doors_planner.policy import (
    DoorLink, DoorCandidate,
    DOOR_WIDTHS, OPEN_PLAN_PAIRS,
    _door_width_for, _door_subtype,
    _is_bathroom_type, _is_service_type, _is_core_type, _is_transit_type,
    _door_policy_bonus,
)
from engine.doors_planner.candidates import (
    _collect_door_candidates, _merge_candidate_lists,
    _max_internal_degree, _can_use_candidate,
    _build_link_graph, _collect_component, _components, _connected_to_root,
    _door_on_contact, _door_on_external_wall,
)

# ---------------------------------------------------------------------------
# Spanning-tree door placement
# ---------------------------------------------------------------------------

def _add_candidate_internal_door(
    candidate: DoorCandidate,
    room_by_name: dict[str, PlacedRoom],
    id_gen: _ElementIdGen,
    elements: list[PlacedElement],
    placed_pairs: set[tuple[str, str]],
    links: list[DoorLink],
    room_degree: dict[str, int],
    door_side_by_room: dict[str, WallSide],
    *,
    enforce_degree_limits: bool,
) -> bool:
    pair = tuple(sorted((candidate.a, candidate.b)))
    if pair in placed_pairs:
        return False

    if not _can_use_candidate(candidate, room_by_name, room_degree, enforce_degree_limits=enforce_degree_limits):
        return False

    room = room_by_name.get(candidate.a)
    other = room_by_name.get(candidate.b)
    if room is None or other is None:
        return False

    door = _door_on_contact(id_gen, room, candidate.contact_from_a, candidate.subtype)
    elements.append(door)

    placed_pairs.add(pair)
    links.append(DoorLink(a=pair[0], b=pair[1]))
    room_degree[candidate.a] += 1
    room_degree[candidate.b] += 1

    door_side_by_room.setdefault(candidate.a, candidate.contact_from_a.side)
    door_side_by_room.setdefault(candidate.b, _opposite(candidate.contact_from_a.side))
    return True


def _select_internal_root(rooms: list[PlacedRoom]) -> PlacedRoom | None:
    priorities = ["hallway", "living_room", "dining_room", "kitchen", "garage", "office"]
    for room_type in priorities:
        candidate = next((room for room in rooms if room.room_type == room_type), None)
        if candidate is not None:
            return candidate
    return rooms[0] if rooms else None


def _best_frontier_candidate(
    candidates: list[DoorCandidate],
    connected: set[str],
    placed_pairs: set[tuple[str, str]],
    room_by_name: dict[str, PlacedRoom],
    room_degree: dict[str, int],
    *,
    enforce_degree_limits: bool,
) -> DoorCandidate | None:
    for candidate in candidates:
        pair = tuple(sorted((candidate.a, candidate.b)))
        if pair in placed_pairs:
            continue

        in_a = candidate.a in connected
        in_b = candidate.b in connected
        if in_a == in_b:
            continue

        if not _can_use_candidate(candidate, room_by_name, room_degree, enforce_degree_limits=enforce_degree_limits):
            continue

        return candidate
    return None


def _grow_tree_from_root(
    root_name: str,
    all_room_names: set[str],
    required_room_names: set[str],
    candidates: list[DoorCandidate],
    room_by_name: dict[str, PlacedRoom],
    id_gen: _ElementIdGen,
    elements: list[PlacedElement],
    placed_pairs: set[tuple[str, str]],
    links: list[DoorLink],
    room_degree: dict[str, int],
    door_side_by_room: dict[str, WallSide],
    *,
    enforce_degree_limits: bool,
) -> None:
    while True:
        connected = _connected_to_root(root_name, all_room_names, links)
        if required_room_names.issubset(connected):
            return

        candidate = _best_frontier_candidate(
            candidates,
            connected,
            placed_pairs,
            room_by_name,
            room_degree,
            enforce_degree_limits=enforce_degree_limits,
        )
        if candidate is None:
            return

        _add_candidate_internal_door(
            candidate, room_by_name, id_gen, elements, placed_pairs, links,
            room_degree, door_side_by_room, enforce_degree_limits=enforce_degree_limits,
        )


def _best_component_bridge_candidate(
    room_names: set[str],
    links: list[DoorLink],
    candidates: list[DoorCandidate],
    placed_pairs: set[tuple[str, str]],
    room_by_name: dict[str, PlacedRoom],
    room_degree: dict[str, int],
    *,
    enforce_degree_limits: bool,
) -> DoorCandidate | None:
    comps = _components(sorted(room_names), links)
    comp_idx = {name: i for i, comp in enumerate(comps) for name in comp}

    for candidate in candidates:
        pair = tuple(sorted((candidate.a, candidate.b)))
        if pair in placed_pairs:
            continue
        if comp_idx.get(candidate.a) == comp_idx.get(candidate.b):
            continue
        if not _can_use_candidate(candidate, room_by_name, room_degree, enforce_degree_limits=enforce_degree_limits):
            continue
        return candidate

    return None


def _bridge_components_with_candidates(
    room_names: set[str],
    links: list[DoorLink],
    candidates: list[DoorCandidate],
    room_by_name: dict[str, PlacedRoom],
    id_gen: _ElementIdGen,
    elements: list[PlacedElement],
    placed_pairs: set[tuple[str, str]],
    room_degree: dict[str, int],
    door_side_by_room: dict[str, WallSide],
) -> bool:
    if len(room_names) <= 1:
        return True

    while True:
        comps = _components(sorted(room_names), links)
        if len(comps) <= 1:
            return True

        candidate = _best_component_bridge_candidate(
            room_names, links, candidates, placed_pairs, room_by_name,
            room_degree, enforce_degree_limits=True,
        )
        enforce_limits = True
        if candidate is None:
            candidate = _best_component_bridge_candidate(
                room_names, links, candidates, placed_pairs, room_by_name,
                room_degree, enforce_degree_limits=False,
            )
            enforce_limits = False

        if candidate is None:
            return False

        _add_candidate_internal_door(
            candidate, room_by_name, id_gen, elements, placed_pairs, links,
            room_degree, door_side_by_room, enforce_degree_limits=enforce_limits,
        )


# ---------------------------------------------------------------------------
# Suite–bathroom mandatory link
# ---------------------------------------------------------------------------

def _suite_candidates_for_bathroom(
    bathroom_name: str,
    candidates: list[DoorCandidate],
    room_by_name: dict[str, PlacedRoom],
) -> list[DoorCandidate]:
    options: list[DoorCandidate] = []
    for candidate in candidates:
        if bathroom_name not in (candidate.a, candidate.b):
            continue
        other_name = candidate.b if candidate.a == bathroom_name else candidate.a
        other = room_by_name.get(other_name)
        if other is None or other.room_type != "suite":
            continue
        options.append(candidate)
    return options


def _add_mandatory_suite_bathroom_links(
    rooms: list[PlacedRoom],
    room_by_name: dict[str, PlacedRoom],
    candidates: list[DoorCandidate],
    id_gen: _ElementIdGen,
    elements: list[PlacedElement],
    placed_pairs: set[tuple[str, str]],
    links: list[DoorLink],
    room_degree: dict[str, int],
    door_side_by_room: dict[str, WallSide],
    warnings: list[str],
) -> None:
    for room in rooms:
        if room.room_type != "bathroom_suite":
            continue

        options = _suite_candidates_for_bathroom(room.name, candidates, room_by_name)
        if not options:
            warnings.append(f"{room.name}: sem conexão direta com a suíte")
            continue

        _add_candidate_internal_door(
            options[0], room_by_name, id_gen, elements, placed_pairs, links,
            room_degree, door_side_by_room, enforce_degree_limits=False,
        )


def _find_pair_candidate(
    candidates: list[DoorCandidate],
    room_a: str,
    room_b: str,
) -> DoorCandidate | None:
    pair = frozenset((room_a, room_b))
    for candidate in candidates:
        if frozenset((candidate.a, candidate.b)) == pair:
            return candidate
    return None


def _add_mandatory_garage_entry_link(
    rooms: list[PlacedRoom],
    room_by_name: dict[str, PlacedRoom],
    candidates: list[DoorCandidate],
    id_gen: _ElementIdGen,
    elements: list[PlacedElement],
    placed_pairs: set[tuple[str, str]],
    links: list[DoorLink],
    room_degree: dict[str, int],
    door_side_by_room: dict[str, WallSide],
    warnings: list[str],
) -> None:
    garage = next((room for room in rooms if room.room_type == "garage"), None)
    if garage is None:
        return

    preferred_targets: list[PlacedRoom] = []
    for room_type in ("hallway", "living_room", "dining_room"):
        target = next((room for room in rooms if room.room_type == room_type), None)
        if target is not None:
            preferred_targets.append(target)

    if not preferred_targets:
        warnings.append("Garagem sem sala/hall para acesso interno obrigatório")
        return

    for target in preferred_targets:
        pair = tuple(sorted((garage.name, target.name)))
        if pair in placed_pairs:
            return

        candidate = _find_pair_candidate(candidates, garage.name, target.name)
        if candidate is None:
            continue

        if _add_candidate_internal_door(
            candidate,
            room_by_name,
            id_gen,
            elements,
            placed_pairs,
            links,
            room_degree,
            door_side_by_room,
            enforce_degree_limits=False,
        ):
            return

    warnings.append("Garagem sem contato direto com hall/sala para porta interna obrigatória")


# ---------------------------------------------------------------------------
# Optional open-plan link
# ---------------------------------------------------------------------------

def _is_valid_optional_open_plan_candidate(
    candidate: DoorCandidate,
    room_by_name: dict[str, PlacedRoom],
    room_degree: dict[str, int],
) -> bool:
    if candidate.subtype != "open_passage":
        return False

    room_a = room_by_name.get(candidate.a)
    room_b = room_by_name.get(candidate.b)
    if room_a is None or room_b is None:
        return False

    if room_degree.get(candidate.a, 0) >= 5 or room_degree.get(candidate.b, 0) >= 5:
        return False

    return _is_transit_type(room_a.room_type) and _is_transit_type(room_b.room_type)


def _desired_open_plan_links(room_by_name: dict[str, PlacedRoom]) -> int:
    types = {room.room_type for room in room_by_name.values()}
    has_living = "living_room" in types
    has_dining = "dining_room" in types
    has_kitchen = "kitchen" in types

    if has_living and has_dining and has_kitchen:
        return 2
    if has_living and (has_dining or has_kitchen):
        return 1
    return 0


def _add_open_plan_candidates(
    candidates: list[DoorCandidate],
    room_by_name: dict[str, PlacedRoom],
    id_gen: _ElementIdGen,
    elements: list[PlacedElement],
    placed_pairs: set[tuple[str, str]],
    links: list[DoorLink],
    room_degree: dict[str, int],
    door_side_by_room: dict[str, WallSide],
    *,
    enforce_limits: bool,
    desired: int,
    current: int,
) -> int:
    for candidate in candidates:
        if current >= desired:
            break
        if not _is_valid_optional_open_plan_candidate(candidate, room_by_name, room_degree):
            continue
        if _add_candidate_internal_door(
            candidate,
            room_by_name,
            id_gen,
            elements,
            placed_pairs,
            links,
            room_degree,
            door_side_by_room,
            enforce_degree_limits=enforce_limits,
        ):
            current += 1
    return current


def _add_optional_open_plan_link(
    candidates: list[DoorCandidate],
    room_by_name: dict[str, PlacedRoom],
    id_gen: _ElementIdGen,
    elements: list[PlacedElement],
    placed_pairs: set[tuple[str, str]],
    links: list[DoorLink],
    room_degree: dict[str, int],
    door_side_by_room: dict[str, WallSide],
) -> None:
    desired = _desired_open_plan_links(room_by_name)
    if desired <= 0:
        return

    current = sum(1 for e in elements if e.category == "door" and e.subtype == "open_passage")
    if current >= desired:
        return

    current = _add_open_plan_candidates(
        candidates,
        room_by_name,
        id_gen,
        elements,
        placed_pairs,
        links,
        room_degree,
        door_side_by_room,
        enforce_limits=True,
        desired=desired,
        current=current,
    )
    if current >= desired:
        return

    _add_open_plan_candidates(
        candidates,
        room_by_name,
        id_gen,
        elements,
        placed_pairs,
        links,
        room_degree,
        door_side_by_room,
        enforce_limits=False,
        desired=desired,
        current=current,
    )


# ---------------------------------------------------------------------------
# External doors
# ---------------------------------------------------------------------------

def _choose_external_door_wall(room: PlacedRoom, walls: list[ExternalWall]) -> ExternalWall | None:
    if not walls:
        return None

    preferred_by_type: dict[str, tuple[WallSide, ...]] = {
        "living_room": ("south", "west", "east", "north"),
        "dining_room": ("south", "west", "east", "north"),
        "office": ("south", "west", "east", "north"),
        "kitchen": ("north", "east", "west", "south"),
        "laundry": ("north", "east", "west", "south"),
        "garage": ("south", "west", "east", "north"),
    }
    pref = preferred_by_type.get(room.room_type, ("south", "east", "west", "north"))

    sorted_walls = sorted(walls, key=lambda w: w.length, reverse=True)
    for side in pref:
        for w in sorted_walls:
            if w.side == side and w.length >= 0.9:
                return w

    return sorted_walls[0] if sorted_walls else None


def _add_external_doors_for_isolated_rooms(
    ordered_rooms: list[PlacedRoom],
    external_walls: dict[str, list[ExternalWall]],
    id_gen: _ElementIdGen,
    elements: list[PlacedElement],
    room_degree: dict[str, int],
    door_side_by_room: dict[str, WallSide],
    warnings: list[str],
) -> None:
    externally_accessible = {
        "living_room",
        "dining_room",
        "kitchen",
        "laundry",
        "office",
        "garage",
        "storage",
        "terrace",
        "balcony",
    }

    for room in ordered_rooms:
        if room.room_type == "hallway" or room_degree.get(room.name, 0) > 0:
            continue

        if room.room_type not in externally_accessible:
            warnings.append(f"{room.name}: isolado sem ligação interna mediada por circulação")
            continue

        ext = _choose_external_door_wall(room, external_walls.get(room.name, []))
        if ext is None:
            warnings.append(f"{room.name}: sem parede adequada para porta")
            continue

        elements.append(_door_on_external_wall(id_gen, room, ext, subtype="entry_door"))
        room_degree[room.name] += 1
        door_side_by_room.setdefault(room.name, ext.side)


def _ensure_primary_entry_door(
    rooms: list[PlacedRoom],
    external_walls: dict[str, list[ExternalWall]],
    id_gen: _ElementIdGen,
    elements: list[PlacedElement],
    door_side_by_room: dict[str, WallSide],
) -> None:
    garage = next((r for r in rooms if r.room_type == "garage"), None)
    if garage is not None:
        has_garage_entry = any(
            e.category == "door" and e.subtype == "entry_door" and e.room_name == garage.name
            for e in elements
        )
        if not has_garage_entry:
            ext = _choose_external_door_wall(garage, external_walls.get(garage.name, []))
            if ext is not None:
                elements.append(_door_on_external_wall(id_gen, garage, ext, subtype="entry_door"))
                door_side_by_room.setdefault(garage.name, ext.side)
                return

    if any(e.category == "door" and e.subtype == "entry_door" for e in elements):
        return

    priorities = ["living_room", "office", "dining_room", "garage"]
    for room_type in priorities:
        candidate = next((r for r in rooms if r.room_type == room_type), None)
        if candidate is None:
            continue
        ext = _choose_external_door_wall(candidate, external_walls.get(candidate.name, []))
        if ext is None:
            continue
        elements.append(_door_on_external_wall(id_gen, candidate, ext, subtype="entry_door"))
        door_side_by_room.setdefault(candidate.name, ext.side)
        return


def _ensure_garage_gate(
    rooms: list[PlacedRoom],
    external_walls: dict[str, list[ExternalWall]],
    id_gen: _ElementIdGen,
    elements: list[PlacedElement],
    door_side_by_room: dict[str, WallSide],
) -> None:
    garage = next((r for r in rooms if r.room_type == "garage"), None)
    if garage is None:
        return

    if any(e.category == "door" and e.room_name == garage.name and e.subtype == "garage_gate" for e in elements):
        return

    ext = _choose_external_door_wall(garage, external_walls.get(garage.name, []))
    if ext is None:
        return

    elements.append(_door_on_external_wall(id_gen, garage, ext, subtype="garage_gate"))
    door_side_by_room.setdefault(garage.name, ext.side)


