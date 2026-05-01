"""
Helpers internos compartilhados pelos validadores: grafo de portas e geometria de cômodos.
"""

from __future__ import annotations

from collections import deque

from rules.validation.models import EPS

def _build_door_graph(rooms: list[dict], elements: list[dict]) -> dict[str, set[str]]:
    """Constrói grafo de conectividade a partir das portas entre cômodos."""
    room_names = {r["name"] for r in rooms}
    graph: dict[str, set[str]] = {n: set() for n in room_names}

    doors = [e for e in elements if e.get("category") == "door" and e.get("subtype") != "garage_gate"]
    room_by_name = {r["name"]: r for r in rooms}

    for door in doors:
        anchor_name: str = door.get("room_name", "")
        if not anchor_name or anchor_name not in room_names:
            continue

        anchor_room = room_by_name[anchor_name]
        anchor_type: str = anchor_room.get("room_type", "")
        door_wall = door.get("wall")
        door_x: float = door.get("x", 0)
        door_y: float = door.get("y", 0)
        door_w: float = door.get("width", 0)

        for other in rooms:
            if other["name"] == anchor_name:
                continue
            if _door_touches_room(door_x, door_y, door_w, door_wall, other):
                graph[anchor_name].add(other["name"])
                graph[other["name"]].add(anchor_name)

    return graph


def _door_touches_room(dx: float, dy: float, dw: float, wall: str | None, room: dict) -> bool:
    rx, ry = room["x"], room["y"]
    rr = rx + room["width"]
    rt = ry + room["height"]
    # Use 0.20 m tolerance — snap_to_grid can place room walls up to 0.15 m
    # from the planned position; the door is placed at the planning-time wall,
    # not the snapped-room wall.
    DOOR_TOL = 0.20

    if wall in ("north", "south"):
        door_start = dx
        door_end = dx + dw
        seg_overlap = max(0.0, min(door_end, rr) - max(door_start, rx))
        if seg_overlap < 0.20:
            return False
        if wall == "north":
            return abs(dy - rt) < DOOR_TOL or abs(dy - ry) < DOOR_TOL
        return abs(dy - ry) < DOOR_TOL or abs(dy - rt) < DOOR_TOL
    elif wall in ("east", "west"):
        door_start = dy
        door_end = dy + dw
        seg_overlap = max(0.0, min(door_end, rt) - max(door_start, ry))
        if seg_overlap < 0.20:
            return False
        if wall == "east":
            return abs(dx - rr) < DOOR_TOL or abs(dx - rx) < DOOR_TOL
        return abs(dx - rx) < DOOR_TOL or abs(dx - rr) < DOOR_TOL
    return False


def _connected_component(start: str, graph: dict[str, set[str]]) -> set[str]:
    comp: set[str] = set()
    dq: deque[str] = deque([start])
    comp.add(start)
    while dq:
        cur = dq.popleft()
        for nxt in graph.get(cur, set()):
            if nxt not in comp:
                comp.add(nxt)
                dq.append(nxt)
    return comp


def _graph_components(graph: dict[str, set[str]]) -> list[set[str]]:
    seen: set[str] = set()
    comps: list[set[str]] = []
    for node in graph:
        if node not in seen:
            c = _connected_component(node, graph)
            seen |= c
            comps.append(c)
    return comps


def _bfs_hops(start: str, graph: dict[str, set[str]]) -> dict[str, int]:
    dist: dict[str, int] = {start: 0}
    dq: deque[str] = deque([start])
    while dq:
        cur = dq.popleft()
        for nxt in graph.get(cur, set()):
            if nxt not in dist:
                dist[nxt] = dist[cur] + 1
                dq.append(nxt)
    return dist


# ---------------------------------------------------------------------------
# Internal helpers — geometry
# ---------------------------------------------------------------------------

def _rooms_share_wall(a: dict, b: dict) -> bool:
    ax, ay = a["x"], a["y"]
    ar, at = ax + a["width"], ay + a["height"]
    bx, by = b["x"], b["y"]
    br, bt = bx + b["width"], by + b["height"]

    # Vertical shared wall
    if abs(ar - bx) < EPS or abs(br - ax) < EPS:
        ov = max(0.0, min(at, bt) - max(ay, by))
        if ov > 0.30:
            return True

    # Horizontal shared wall
    if abs(at - by) < EPS or abs(bt - ay) < EPS:
        ov = max(0.0, min(ar, br) - max(ax, bx))
        if ov > 0.30:
            return True

    return False


def _room_on_external_wall(room: dict, usable: dict) -> bool:
    # Use 0.20 m tolerance — rooms near the usable boundary may be 0–0.15 m
    # off due to snap-to-grid rounding of band start positions.
    WALL_TOL = 0.20
    ux, uy = usable["x"], usable["y"]
    uw, ud = usable["width"], usable["depth"]
    rx, ry = room["x"], room["y"]
    rr = rx + room["width"]
    rt = ry + room["height"]
    return (
        abs(rx - ux) < WALL_TOL
        or abs(rr - (ux + uw)) < WALL_TOL
        or abs(ry - uy) < WALL_TOL
        or abs(rt - (uy + ud)) < WALL_TOL
    )


def _window_area_for_room(room_name: str, elements: list[dict]) -> float:
    # Use standard glazing height of 1.20 m — the stored `height` is wall thickness (0.12 m)
    STANDARD_GLAZING_H = 1.20
    return sum(
        e.get("width", 0) * STANDARD_GLAZING_H
        for e in elements
        if e.get("category") == "window" and e.get("room_name") == room_name
    )


def _has_window(room_name: str, elements: list[dict]) -> bool:
    return any(
        e.get("category") == "window" and e.get("room_name") == room_name
        for e in elements
    )


def _cardinal_of_wall(wall_side: str, terrain_orientation: str) -> str:
    """Converte lado de parede (south/north/east/west) para ponto cardeal real.
    terrain_orientation indica para onde aponta a fachada frontal (sul da planta)."""
    rotation_map: dict[str, dict[str, str]] = {
        "north": {"south": "north", "north": "south", "east": "east",  "west": "west"},
        "south": {"south": "south", "north": "north", "east": "west",  "west": "east"},
        "east":  {"south": "east",  "north": "west",  "east": "north", "west": "south"},
        "west":  {"south": "west",  "north": "east",  "east": "south", "west": "north"},
    }
    return rotation_map.get(terrain_orientation, {}).get(wall_side, wall_side)


def _room_cardinal_side(room: dict, usable: dict, terrain_orientation: str) -> str | None:
    """Retorna o ponto cardeal da parede externa principal do cômodo, ou None."""
    WALL_TOL = 0.20
    ux, uy = usable["x"], usable["y"]
    uw, ud = usable["width"], usable["depth"]
    rx, ry = room["x"], room["y"]
    rr = rx + room["width"]
    rt = ry + room["height"]

    if abs(ry - uy) < WALL_TOL:
        return _cardinal_of_wall("south", terrain_orientation)
    if abs(rt - (uy + ud)) < WALL_TOL:
        return _cardinal_of_wall("north", terrain_orientation)
    if abs(rx - ux) < WALL_TOL:
        return _cardinal_of_wall("west", terrain_orientation)
    if abs(rr - (ux + uw)) < WALL_TOL:
        return _cardinal_of_wall("east", terrain_orientation)
    return None


# ---------------------------------------------------------------------------
# C — Conectividade e circulação (Seção 19.1)
# ---------------------------------------------------------------------------

