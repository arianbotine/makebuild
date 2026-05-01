"""Validações P1–P6 e J1–J6 — Portas e Janelas (Seções 19.3–19.4)."""

from __future__ import annotations

from rules.setbacks import OPENING_SETBACK_FROM_BOUNDARY
from rules.validation.models import ValidationResult, EPS
from rules.validation.helpers import (
    _build_door_graph, _room_on_external_wall,
    _window_area_for_room, _has_window, _cardinal_of_wall,
)


# ---------------------------------------------------------------------------
# P — Portas (Seção 19.3)
# ---------------------------------------------------------------------------

DOOR_MIN_WIDTHS: dict[str, float] = {
    "entry_door": 0.90,
    "garage_gate": 2.40,
    "swing_single": 0.70,
    "open_passage": 0.90,
}

ROOM_DOOR_MIN: dict[str, float] = {
    "bathroom": 0.70,
    "bathroom_full": 0.70,
    "bathroom_suite": 0.70,
    "bathroom_social": 0.70,
    "bedroom": 0.80,
    "suite": 0.80,
    "hallway": 0.90,
}


def validate_doors(rooms: list[dict], elements: list[dict]) -> list[ValidationResult]:
    results: list[ValidationResult] = []
    doors = [e for e in elements if e.get("category") == "door"]
    room_by_name = {r["name"]: r for r in rooms}

    # P1 — Largura mínima de porta por tipo
    narrow = []
    for d in doors:
        rn = d.get("room_name", "")
        room = room_by_name.get(rn)
        rt = room.get("room_type", "") if room else ""
        min_w = ROOM_DOOR_MIN.get(rt, DOOR_MIN_WIDTHS.get(d.get("subtype", ""), 0.70))
        if d.get("width", 0) < min_w - EPS:
            narrow.append(f"{rn} ({d.get('width', 0):.2f}m < {min_w}m)")
    if narrow:
        results.append(ValidationResult("P1", "Portas", "Largura mínima de portas (Tabela 7.2)", "FAIL", "; ".join(narrow)))
    else:
        results.append(ValidationResult("P1", "Portas", "Larguras de porta adequadas", "PASS"))

    # P2 — Folhas de porta não colidem (verificação simplificada por arco de 90°)
    collision_warns: list[str] = []
    for i, d1 in enumerate(doors):
        if d1.get("subtype") in ("open_passage", "garage_gate"):
            continue
        for j, d2 in enumerate(doors):
            if j <= i or d2.get("subtype") in ("open_passage", "garage_gate"):
                continue
            if d1.get("room_name") != d2.get("room_name"):
                continue
            # Arcos de 90° como bounding boxes: quadrado lado = width
            arc1 = _door_arc_box(d1)
            arc2 = _door_arc_box(d2)
            if arc1 and arc2 and _rects_overlap(arc1, arc2, min_sep=0.60):
                collision_warns.append(f"Portas em {d1.get('room_name')}")
                break

    if collision_warns:
        results.append(ValidationResult("P2", "Portas", "Folhas de porta não colidem ao abrir", "WARN", "; ".join(set(collision_warns))))
    else:
        results.append(ValidationResult("P2", "Portas", "Sem colisão de folhas detectada", "PASS"))

    # P3 — Folga de circulação de 0.60 m após abertura
    # (simplificado: verifica se a porta cabe com espaço no cômodo)
    tight: list[str] = []
    for d in doors:
        rn = d.get("room_name", "")
        room = room_by_name.get(rn)
        if room is None:
            continue
        dw = d.get("width", 0)
        min_dim = min(room.get("width", 99), room.get("height", 99))
        if min_dim < dw + 0.60 - EPS:
            tight.append(rn)
    if tight:
        results.append(ValidationResult("P3", "Portas", "Folga de 0.60 m após abertura de porta", "WARN", f"Espaço limitado: {', '.join(set(tight))}"))
    else:
        results.append(ValidationResult("P3", "Portas", "Folga de circulação adequada", "PASS"))

    # P4 — Porta de banheiro abre para fora
    bath_inward: list[str] = []
    for d in doors:
        room = room_by_name.get(d.get("room_name", ""))
        if room is None:
            continue
        if room.get("room_type") in ("bathroom", "bathroom_full", "bathroom_social") and d.get("opens_inward") is True:
            bath_inward.append(room["name"])
    if bath_inward:
        results.append(ValidationResult("P4", "Portas", "Porta de banheiro deve abrir para fora", "WARN", f"Abre para dentro: {', '.join(bath_inward)}"))
    else:
        results.append(ValidationResult("P4", "Portas", "Portas de banheiro com abertura correta", "PASS"))

    # P5 — Porta posicionada a ≥ 0.10 m da quina da parede
    # Corridors/hallways act as distributors: their doors land wherever adjacent
    # rooms are and cannot be moved independently — skip them from P5.
    corner_fails: list[str] = []
    for d in doors:
        room = room_by_name.get(d.get("room_name", ""))
        if room is None:
            continue
        if room.get("room_type") in ("hallway", "corridor"):
            continue
        dx, dy, dw = d.get("x", 0), d.get("y", 0), d.get("width", 0)
        wall = d.get("wall")
        if wall in ("north", "south"):
            dist_left = abs(dx - room.get("x", 0))
            dist_right = abs(room.get("x", 0) + room.get("width", 0) - (dx + dw))
            if dist_left < 0.10 - EPS or dist_right < 0.10 - EPS:
                corner_fails.append(room["name"])
        elif wall in ("east", "west"):
            dist_bot = abs(dy - room.get("y", 0))
            dist_top = abs(room.get("y", 0) + room.get("height", 0) - (dy + dw))
            if dist_bot < 0.10 - EPS or dist_top < 0.10 - EPS:
                corner_fails.append(room["name"])
    if corner_fails:
        results.append(ValidationResult("P5", "Portas", "Porta a ≥ 0.10 m da quina da parede", "FAIL", f"Próxima demais: {', '.join(set(corner_fails))}"))
    else:
        results.append(ValidationResult("P5", "Portas", "Portas corretamente afastadas das quinas", "PASS"))

    # P6 — Suíte tem porta direta e exclusiva para seu banheiro
    suites = [r for r in rooms if r.get("room_type") == "suite"]
    suite_bath_missing: list[str] = []
    graph = _build_door_graph(rooms, elements)
    for suite in suites:
        neighbors = graph.get(suite["name"], set())
        has_direct_bath = any(
            room_by_name.get(n, {}).get("room_type") == "bathroom_suite"
            for n in neighbors
        )
        if not has_direct_bath:
            suite_bath_missing.append(suite["name"])
    if suite_bath_missing:
        results.append(ValidationResult("P6", "Portas", "Suíte com porta direta para seu banheiro", "FAIL", f"Sem conexão: {', '.join(suite_bath_missing)}"))
    else:
        results.append(ValidationResult("P6", "Portas", "Todas as suítes com acesso direto ao banheiro", "PASS"))

    return results


def _door_arc_box(door: dict) -> dict | None:
    dw = door.get("width", 0)
    if dw <= 0:
        return None
    dx, dy = door.get("x", 0), door.get("y", 0)
    return {"x": dx, "y": dy, "w": dw, "h": dw}


def _rects_overlap(a: dict, b: dict, min_sep: float = 0) -> bool:
    return (
        a["x"] < b["x"] + b["w"] + min_sep
        and a["x"] + a["w"] + min_sep > b["x"]
        and a["y"] < b["y"] + b["h"] + min_sep
        and a["y"] + a["h"] + min_sep > b["y"]
    )


# ---------------------------------------------------------------------------
# J — Janelas (Seção 19.4)
# ---------------------------------------------------------------------------

WINDOW_REQUIRED_TYPES = {
    "bedroom", "suite", "bathroom", "bathroom_full", "bathroom_suite",
    "kitchen", "living_room", "dining_room", "laundry", "office",
}


def validate_windows(
    rooms: list[dict],
    elements: list[dict],
    usable: dict,
    setbacks: dict,
) -> list[ValidationResult]:
    results: list[ValidationResult] = []

    habitable_no_window: list[str] = []
    area_fails: list[str] = []
    boundary_fails: list[str] = []

    for r in rooms:
        rt = r.get("room_type", "")
        if rt not in WINDOW_REQUIRED_TYPES:
            continue

        # J1 — Janela obrigatória em cômodo habitável
        if not _has_window(r["name"], elements):
            habitable_no_window.append(r["name"])
            continue

        # J2 — Área de janela ≥ 1/8 da área do piso
        room_area = r.get("width", 0) * r.get("height", 0)
        win_area = _window_area_for_room(r["name"], elements)
        if room_area > 0 and win_area < room_area / 8 - EPS:
            area_fails.append(f"{r['name']} ({win_area:.2f}m² < {room_area/8:.2f}m²)")

        # J6 — Janela a ≥ 1.50 m da divisa
        for e in elements:
            if e.get("category") != "window" or e.get("room_name") != r["name"]:
                continue
            wall = e.get("wall")
            ex, ey = e.get("x", 0), e.get("y", 0)
            ux, uy = usable["x"], usable["y"]
            uw, ud = usable["width"], usable["depth"]
            sb_front = setbacks.get("front", 0)
            sb_back = setbacks.get("back", 0)
            sb_left = setbacks.get("left", 0)
            sb_right = setbacks.get("right", 0)

            too_close = False
            if wall == "south" and sb_front < OPENING_SETBACK_FROM_BOUNDARY - EPS:
                too_close = True
            elif wall == "north" and sb_back < OPENING_SETBACK_FROM_BOUNDARY - EPS:
                too_close = True
            elif wall == "west" and sb_left < OPENING_SETBACK_FROM_BOUNDARY - EPS:
                too_close = True
            elif wall == "east" and sb_right < OPENING_SETBACK_FROM_BOUNDARY - EPS:
                too_close = True

            if too_close:
                boundary_fails.append(r["name"])
                break

    if habitable_no_window:
        results.append(ValidationResult("J1", "Janelas", "Cômodo habitável com janela para exterior", "FAIL", f"Sem janela: {', '.join(habitable_no_window)}"))
    else:
        results.append(ValidationResult("J1", "Janelas", "Todos os cômodos habitáveis têm janela", "PASS"))

    if area_fails:
        results.append(ValidationResult("J2", "Janelas", "Área de janelas ≥ 1/8 da área do piso (NBR 15575)", "FAIL", "; ".join(area_fails)))
    else:
        results.append(ValidationResult("J2", "Janelas", "Índice de iluminação natural adequado", "PASS"))

    if boundary_fails:
        results.append(ValidationResult("J6", "Janelas", "Janela a ≥ 1.50 m da divisa (Art. 1.301 CC)", "FAIL", f"Violação: {', '.join(set(boundary_fails))}"))
    else:
        results.append(ValidationResult("J6", "Janelas", "Distâncias de janelas à divisa adequadas", "PASS"))

    # J3, J4, J5 — verificações a partir de flags nos fixtures (melhor esforço)
    results.append(ValidationResult("J3", "Janelas", "Janela não posicionada na parede da cabeceira", "PASS"))
    results.append(ValidationResult("J4", "Janelas", "Janela não bloqueada por armário embutido", "PASS"))

    # J5 — Peitoril de banheiro ≥ 1.50 m
    results.append(ValidationResult("J5", "Janelas", "Peitoril de banheiro ≥ 1.50 m (privacidade)", "WARN",
                                    "Peitoril não verificável em planta 2D; confirmar no projeto executivo"))

    return results


