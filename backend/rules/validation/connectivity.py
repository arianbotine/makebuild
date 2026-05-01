"""Validações C1–C5 — Conectividade e circulação (Seção 19.1)."""

from __future__ import annotations

from rules.setbacks import CORRIDOR_MIN_WIDTH
from rules.validation.models import ValidationResult, EPS
from rules.validation.helpers import _build_door_graph, _door_touches_room, _graph_components, _bfs_hops

def validate_connectivity(rooms: list[dict], elements: list[dict]) -> list[ValidationResult]:
    results: list[ValidationResult] = []

    habitable_types = {
        "bedroom", "suite", "bathroom", "bathroom_full", "bathroom_suite",
        "bathroom_social", "living_room", "dining_room", "kitchen",
        "laundry", "office", "garage", "hallway", "storage",
    }
    habitable = [r for r in rooms if r.get("room_type") in habitable_types]
    if not habitable:
        return results

    graph = _build_door_graph(rooms, elements)
    comps = _graph_components({n: graph.get(n, set()) for n in (r["name"] for r in habitable)})

    # C1 — Todo cômodo habitável tem ao menos 1 porta
    rooms_with_door = set()
    for e in elements:
        if e.get("category") == "door":
            rooms_with_door.add(e.get("room_name"))
            for r in rooms:
                if r["name"] != e.get("room_name") and _door_touches_room(
                    e.get("x", 0), e.get("y", 0), e.get("width", 0), e.get("wall"), r
                ):
                    rooms_with_door.add(r["name"])

    no_door = [r["name"] for r in habitable if r["name"] not in rooms_with_door and r.get("room_type") != "terrace"]
    if no_door:
        results.append(ValidationResult("C1", "Circulação", "Todo cômodo habitável deve ter ao menos 1 porta", "FAIL", f"Sem porta: {', '.join(no_door)}"))
    else:
        results.append(ValidationResult("C1", "Circulação", "Todos os cômodos têm porta", "PASS"))

    # C2 — Cômodo íntimo não é corredor de passagem (grau > limite por tipo)
    # bathroom_suite/bathroom_full: private en-suite, degree ≤ 1 (only own suite)
    # bathroom: shared/guest bathroom, degree ≤ 2 (e.g. hallway + living room)
    # bedroom: degree ≤ 2 (hallway + possibly one en-suite connection)
    max_degree = {"bathroom_suite": 1, "bathroom_full": 1, "bedroom": 2, "bathroom": 2}
    passthrough = [
        r["name"] for r in rooms
        if r.get("room_type") in max_degree and len(graph.get(r["name"], set())) > max_degree[r["room_type"]]
    ]
    if passthrough:
        results.append(ValidationResult("C2", "Circulação", "Cômodo íntimo usado como corredor", "FAIL", f"Passagem indevida: {', '.join(passthrough)}"))
    else:
        results.append(ValidationResult("C2", "Circulação", "Nenhum cômodo íntimo usado como corredor", "PASS"))

    # C3 — Grafo conectado (todos os cômodos alcançáveis)
    if len(comps) > 1:
        biggest = max(comps, key=len)
        isolated = [n for comp in comps if comp is not biggest for n in comp]
        results.append(ValidationResult("C3", "Circulação", "Todos os cômodos devem ser alcançáveis", "FAIL", f"Isolados: {', '.join(sorted(isolated)[:4])}"))
    else:
        results.append(ValidationResult("C3", "Circulação", "Planta totalmente conectada", "PASS"))

    # C4 — Nº máx. de saltos do hall ao cômodo mais afastado ≤ 3
    root = next(
        (r["name"] for r in rooms if r.get("room_type") == "hallway"),
        next((r["name"] for r in rooms if r.get("room_type") == "living_room"), None),
    )
    if root and root in graph:
        hops = _bfs_hops(root, graph)
        max_hop = max((v for v in hops.values()), default=0)
        if max_hop > 3:
            results.append(ValidationResult("C4", "Circulação", "Máx 3 saltos do hall ao cômodo mais afastado", "WARN", f"Máx encontrado: {max_hop} saltos"))
        else:
            results.append(ValidationResult("C4", "Circulação", "Distância de circulação adequada", "PASS"))

    # C5 — Largura de corredores ≥ 0.90 m
    narrow_corridors = [
        r["name"] for r in rooms
        if r.get("room_type") in ("hallway", "corridor") and min(r.get("width", 99), r.get("height", 99)) < CORRIDOR_MIN_WIDTH - EPS
    ]
    if narrow_corridors:
        results.append(ValidationResult("C5", "Circulação", "Largura de corredor ≥ 0.90 m", "FAIL", f"Estreito: {', '.join(narrow_corridors)}"))
    else:
        results.append(ValidationResult("C5", "Circulação", "Largura de corredores adequada", "PASS"))

    return results


# ---------------------------------------------------------------------------
# D — Dimensionamento de cômodos (Seção 19.2)
# ---------------------------------------------------------------------------

