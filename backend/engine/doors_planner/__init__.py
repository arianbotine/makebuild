"""
Planejador de portas — public API.

    from engine.doors_planner import plan_doors

plan_doors() retorna (elements, door_sides) para uso em elements_planner.py.
"""

from __future__ import annotations
from collections import defaultdict

from engine.room_placer import PlacedRoom
from engine.plan_geometry import PlacedElement, RoomContact, ExternalWall, WallSide, _ElementIdGen
from engine.doors_planner.policy import (
    DoorLink, DoorCandidate, DOOR_WIDTHS,
    _door_width_for, _door_subtype,
    _is_bathroom_type, _is_service_type, _is_core_type, _is_transit_type,
    _room_order_for_doors,
)
from engine.doors_planner.candidates import (
    _collect_door_candidates, _merge_candidate_lists,
    _max_internal_degree, _can_use_candidate,
    _build_link_graph, _components, _connected_to_root,
    _door_on_contact, _door_on_external_wall,
)
from engine.doors_planner.tree import (
    _add_candidate_internal_door, _select_internal_root,
    _best_frontier_candidate, _grow_tree_from_root,
    _best_component_bridge_candidate, _bridge_components_with_candidates,
    _suite_candidates_for_bathroom, _add_mandatory_suite_bathroom_links,
    _add_mandatory_garage_entry_link,
    _add_optional_open_plan_link,
    _add_external_doors_for_isolated_rooms,
    _ensure_primary_entry_door, _ensure_garage_gate,
)

__all__ = ["plan_doors"]

# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def plan_doors(
    rooms: list[PlacedRoom],
    room_by_name: dict[str, PlacedRoom],
    contacts: dict[str, list[RoomContact]],
    external_walls: dict[str, list[ExternalWall]],
    id_gen: _ElementIdGen,
    warnings: list[str],
) -> tuple[list[PlacedElement], dict[str, WallSide]]:
    """
    Place all doors for the given room layout.

    Returns:
      (door_elements, door_side_by_room)
    """
    elements: list[PlacedElement] = []
    door_side_by_room: dict[str, WallSide] = {}
    links: list[DoorLink] = []

    placed_pairs: set[tuple[str, str]] = set()
    room_degree: dict[str, int] = defaultdict(int)

    ordered_rooms = _room_order_for_doors(rooms)

    strict_candidates = _collect_door_candidates(ordered_rooms, room_by_name, contacts, strict=True)
    relaxed_candidates = _collect_door_candidates(ordered_rooms, room_by_name, contacts, strict=False)
    merged_candidates = _merge_candidate_lists(strict_candidates, relaxed_candidates)

    _add_mandatory_suite_bathroom_links(
        ordered_rooms, room_by_name, merged_candidates, id_gen,
        elements, placed_pairs, links, room_degree, door_side_by_room, warnings,
    )

    _add_mandatory_garage_entry_link(
        ordered_rooms, room_by_name, merged_candidates, id_gen,
        elements, placed_pairs, links, room_degree, door_side_by_room, warnings,
    )

    all_room_names = {room.name for room in rooms}
    required_room_names = {room.name for room in rooms if room.room_type != "hallway"}
    root = _select_internal_root(rooms)

    if root is not None:
        _grow_tree_from_root(
            root.name, all_room_names, required_room_names, strict_candidates,
            room_by_name, id_gen, elements, placed_pairs, links,
            room_degree, door_side_by_room, enforce_degree_limits=True,
        )

        connected = _connected_to_root(root.name, all_room_names, links)
        if not required_room_names.issubset(connected):
            _grow_tree_from_root(
                root.name, all_room_names, required_room_names, relaxed_candidates,
                room_by_name, id_gen, elements, placed_pairs, links,
                room_degree, door_side_by_room, enforce_degree_limits=True,
            )

    if not _bridge_components_with_candidates(
        all_room_names, links, relaxed_candidates, room_by_name,
        id_gen, elements, placed_pairs, room_degree, door_side_by_room,
    ):
        warnings.append("Conectividade parcial: alguns cômodos podem exigir passagem indireta")

    _add_optional_open_plan_link(
        merged_candidates, room_by_name, id_gen, elements,
        placed_pairs, links, room_degree, door_side_by_room,
    )

    _add_external_doors_for_isolated_rooms(
        ordered_rooms, external_walls, id_gen, elements, room_degree, door_side_by_room, warnings,
    )
    _ensure_primary_entry_door(rooms, external_walls, id_gen, elements, door_side_by_room)
    _ensure_garage_gate(rooms, external_walls, id_gen, elements, door_side_by_room)

    return elements, door_side_by_room
