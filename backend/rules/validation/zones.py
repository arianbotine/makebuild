"""
Validações Z1–Z5, N1–N6 e A1–A3 — Zonas, Normas e Conforto (Seções 19.5–19.7).
"""

from __future__ import annotations

from rules.room_sizes import MIN_CEILING_HEIGHT
from rules.setbacks import MAX_OCCUPATION_RATE, MAX_UTILIZATION_COEFFICIENT
from rules.adjacency import INTIMATE_ZONE, SERVICE_ZONE, SOCIAL_ZONE, get_zone
from rules.validation.models import ValidationResult, EPS
from rules.validation.helpers import (
    _build_door_graph, _rooms_share_wall, _room_on_external_wall,
    _window_area_for_room, _has_window, _room_cardinal_side,
)

# ---------------------------------------------------------------------------
# Z — Zonas e adjacências (Seção 19.5)
# ---------------------------------------------------------------------------

def validate_zones(rooms: list[dict], house_input, elements: list[dict]) -> list[ValidationResult]:
    results: list[ValidationResult] = []
    graph = _build_door_graph(rooms, elements)
    room_by_name = {r["name"]: r for r in rooms}

    # Z1 — Zona íntima acessada por hall/corredor
    intimate_direct_social: list[str] = []
    for r in rooms:
        if r.get("room_type") not in ("bedroom", "suite"):
            continue
        neighbors = graph.get(r["name"], set())
        for n in neighbors:
            nr = room_by_name.get(n)
            if nr and nr.get("room_type") in SOCIAL_ZONE:
                intimate_direct_social.append(r["name"])
                break

    if intimate_direct_social:
        results.append(ValidationResult("Z1", "Zonas", "Zona íntima acessada por hall/corredor", "WARN", f"Acesso direto da zona social: {', '.join(intimate_direct_social)}"))
    else:
        results.append(ValidationResult("Z1", "Zonas", "Zona íntima protegida por corredor/hall", "PASS"))

    # Z2 — Banheiro social acessado pelo corredor, não por dormitório
    bath_via_bedroom: list[str] = []
    for r in rooms:
        rt = r.get("room_type", "")
        if rt not in ("bathroom", "bathroom_full", "bathroom_social"):
            continue
        neighbors = graph.get(r["name"], set())
        for n in neighbors:
            nr = room_by_name.get(n)
            if nr and nr.get("room_type") in ("bedroom",):
                bath_via_bedroom.append(r["name"])
                break

    if bath_via_bedroom:
        results.append(ValidationResult("Z2", "Zonas", "Banheiro social acessado por corredor, não por dormitório", "FAIL", f"Acesso por quarto: {', '.join(bath_via_bedroom)}"))
    else:
        results.append(ValidationResult("Z2", "Zonas", "Banheiros sociais com acesso correto", "PASS"))

    # Z3 — Cozinha tem acesso à área de serviço (≤ 1 porta)
    kitchen = next((r for r in rooms if r.get("room_type") == "kitchen"), None)
    laundry = next((r for r in rooms if r.get("room_type") == "laundry"), None)
    if kitchen and laundry:
        k_neighbors = graph.get(kitchen["name"], set())
        direct = laundry["name"] in k_neighbors
        indirect = any(
            laundry["name"] in graph.get(n, set())
            for n in k_neighbors
        )
        if not direct and not indirect:
            results.append(ValidationResult("Z3", "Zonas", "Cozinha com acesso à área de serviço", "WARN", "Cozinha e lavanderia sem conexão direta ou a 1 porta"))
        else:
            results.append(ValidationResult("Z3", "Zonas", "Cozinha conectada à área de serviço", "PASS"))

    # Z4 — Garagem não tem acesso direto a dormitório/banheiro
    garage = next((r for r in rooms if r.get("room_type") == "garage"), None)
    if garage:
        g_neighbors = graph.get(garage["name"], set())
        g_direct_private = [
            n for n in g_neighbors
            if room_by_name.get(n, {}).get("room_type") in ("bedroom", "suite", "bathroom", "bathroom_full", "bathroom_suite")
        ]
        if g_direct_private:
            results.append(ValidationResult("Z4", "Zonas", "Garagem sem acesso direto a dormitório/banheiro", "WARN", f"Acesso direto para: {', '.join(g_direct_private)}"))
        else:
            results.append(ValidationResult("Z4", "Zonas", "Garagem com acesso indireto a áreas íntimas", "PASS"))

    # Z5 — Cômodos úmidos na direção de saída dos ventos (informativo)
    results.append(ValidationResult("Z5", "Zonas", "Cômodos úmidos na direção de saída dos ventos", "WARN",
                                    "Posicionamento de ventos dominantes não verificado automaticamente — confirmar com projeto"))

    return results


# ---------------------------------------------------------------------------
# N — Normas e implantação (Seção 19.6)
# ---------------------------------------------------------------------------

def validate_norms(
    rooms: list[dict],
    terrain: dict,
    setbacks: dict,
    usable: dict,
) -> list[ValidationResult]:
    results: list[ValidationResult] = []

    tw = terrain.get("width", 0)
    td = terrain.get("depth", 0)
    terrain_area = tw * td

    # N1 — Recuos respeitados
    uw = usable.get("width", 0)
    ud = usable.get("depth", 0)
    if uw <= 0 or ud <= 0:
        results.append(ValidationResult("N1", "Normas", "Recuos respeitados (Seção 17.1)", "FAIL", "Área edificável nula — recuos inviáveis"))
    else:
        results.append(ValidationResult("N1", "Normas", "Recuos respeitados", "PASS"))

    # N2 — Taxa de Ocupação ≤ 60%
    placed_area = sum(r.get("width", 0) * r.get("height", 0) for r in rooms)
    if terrain_area > 0:
        to = placed_area / terrain_area
        if to > MAX_OCCUPATION_RATE + 0.01:
            results.append(ValidationResult("N2", "Normas", f"Taxa de Ocupação ≤ {MAX_OCCUPATION_RATE*100:.0f}%", "WARN", f"TO atual: {to*100:.1f}%"))
        else:
            results.append(ValidationResult("N2", "Normas", f"Taxa de Ocupação adequada ({to*100:.1f}%)", "PASS"))

    # N3 — Área construída ≤ CA × área do terreno
    if terrain_area > 0:
        ca = placed_area / terrain_area
        if ca > MAX_UTILIZATION_COEFFICIENT + 0.05:
            results.append(ValidationResult("N3", "Normas", f"CA ≤ {MAX_UTILIZATION_COEFFICIENT}", "WARN", f"CA atual: {ca:.2f}"))
        else:
            results.append(ValidationResult("N3", "Normas", f"Coeficiente de aproveitamento adequado ({ca:.2f})", "PASS"))

    # N4 — Cozinha tem janela para exterior
    kitchen = next((r for r in rooms if r.get("room_type") == "kitchen"), None)
    if kitchen and not _room_on_external_wall(kitchen, usable):
        results.append(ValidationResult("N4", "Normas", "Cozinha com janela para exterior (NBR 15575)", "FAIL", "Cozinha sem parede externa — ventilação impossível"))
    else:
        results.append(ValidationResult("N4", "Normas", "Cozinha com acesso a parede externa", "PASS"))

    # N5 — Lavanderia com janela ou porta externa
    laundry = next((r for r in rooms if r.get("room_type") == "laundry"), None)
    if laundry and not _room_on_external_wall(laundry, usable):
        results.append(ValidationResult("N5", "Normas", "Lavanderia com janela ou porta externa", "WARN", "Lavanderia sem parede externa"))
    else:
        results.append(ValidationResult("N5", "Normas", "Lavanderia com acesso a parede externa", "PASS"))

    # N6 — Pé-direito mínimo (metadados apenas — não verificável em planta 2D)
    results.append(ValidationResult("N6", "Normas", "Pé-direito mínimo por cômodo (Seção 7.1)", "WARN",
                                    "Pé-direito não verificável em planta 2D; confirmar no projeto executivo"))

    return results


# ---------------------------------------------------------------------------
# A — Conforto ambiental (Seção 19.7)
# ---------------------------------------------------------------------------

def validate_comfort(
    rooms: list[dict],
    elements: list[dict],
    usable: dict,
    terrain_orientation: str,
) -> list[ValidationResult]:
    results: list[ValidationResult] = []

    # A1 — Dormitório principal não na fachada Oeste sem proteção solar
    west_bedrooms: list[str] = []
    for r in rooms:
        if r.get("room_type") not in ("bedroom", "suite"):
            continue
        cardinal = _room_cardinal_side(r, usable, terrain_orientation)
        if cardinal == "west":
            west_bedrooms.append(r["name"])

    if west_bedrooms:
        results.append(ValidationResult("A1", "Conforto", "Dormitório não na fachada Oeste sem proteção solar", "WARN", f"Fachada Oeste: {', '.join(west_bedrooms)}"))
    else:
        results.append(ValidationResult("A1", "Conforto", "Dormitórios sem exposição crítica ao sol poente", "PASS"))

    # A2 — Ao menos 1 cômodo de permanência com ventilação cruzada
    cross_vent_rooms: list[str] = []
    ext_walls_by_room: dict[str, set[str]] = {}
    ux, uy = usable["x"], usable["y"]
    uw, ud = usable["width"], usable["depth"]

    for r in rooms:
        sides: set[str] = set()
        if abs(r.get("y", 0) - uy) < EPS:
            sides.add("south")
        if abs(r.get("y", 0) + r.get("height", 0) - (uy + ud)) < EPS:
            sides.add("north")
        if abs(r.get("x", 0) - ux) < EPS:
            sides.add("west")
        if abs(r.get("x", 0) + r.get("width", 0) - (ux + uw)) < EPS:
            sides.add("east")
        ext_walls_by_room[r["name"]] = sides

        if len(sides) >= 2 and r.get("room_type") in ("living_room", "dining_room", "bedroom", "suite"):
            cross_vent_rooms.append(r["name"])

    if not cross_vent_rooms:
        results.append(ValidationResult("A2", "Conforto", "Ao menos 1 cômodo de permanência com ventilação cruzada", "WARN", "Nenhum cômodo com aberturas em 2 paredes externas"))
    else:
        results.append(ValidationResult("A2", "Conforto", f"Ventilação cruzada possível em: {', '.join(cross_vent_rooms[:3])}", "PASS"))

    # A3 — Nenhum cômodo habitável completamente cercado por outros (sem parede externa)
    enclosed: list[str] = []
    for r in rooms:
        if r.get("room_type") not in (
            "bedroom", "suite", "living_room", "dining_room", "kitchen", "office"
        ):
            continue
        if not ext_walls_by_room.get(r["name"]):
            enclosed.append(r["name"])

    if enclosed:
        results.append(ValidationResult("A3", "Conforto", "Cômodo habitável sem parede externa", "WARN", f"Completamente interno: {', '.join(enclosed)}"))
    else:
        results.append(ValidationResult("A3", "Conforto", "Todos os cômodos habitáveis com parede externa", "PASS"))

    return results


