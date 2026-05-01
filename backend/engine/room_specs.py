"""
Room Specifications — defines what rooms to build and their target dimensions.

Responsible for:
  - RoomSpec / RoomGroup data structures
  - Building room spec lists from HouseInput (social, service, intimate zones)
  - Pairing suites with their en-suite bathrooms
  - Adjacency-ordered grouping for BSP placement
"""

from __future__ import annotations

from dataclasses import dataclass, field

from rules.room_sizes import get_room_area, get_room_min_dims
from rules.adjacency import get_zone, get_adjacency_score

VARIATION_NAMES: dict[str, tuple[str, str]] = {
    "compact": (
        "Compacta",
        "Layout eficiente com cômodos nos tamanhos mínimos ABNT, ideal para terrenos "
        "pequenos e redução de custos.",
    ),
    "standard": (
        "Padrão",
        "Distribuição equilibrada com 35% a mais de área por cômodo. Boa circulação e "
        "zoneamento claro.",
    ),
    "spacious": (
        "Ampla",
        "Cômodos generosos com 70% a mais que o mínimo. Hall central, ventilação cruzada "
        "e planta de alto padrão.",
    ),
}


# ---------------------------------------------------------------------------
# Data structures
# ---------------------------------------------------------------------------

@dataclass
class RoomSpec:
    name: str
    room_type: str
    target_area: float
    min_width: float
    min_height: float
    zone: str


@dataclass
class RoomGroup:
    """Primary room optionally coupled to attached rooms (suite + en-suite bath)."""

    primary: RoomSpec
    attached: list[RoomSpec] = field(default_factory=list)

    @property
    def total_area(self) -> float:
        return self.primary.target_area + sum(a.target_area for a in self.attached)


# ---------------------------------------------------------------------------
# Spec builders
# ---------------------------------------------------------------------------

def _new_spec(
    name: str,
    room_type: str,
    variation: str,
    zone_override: str | None = None,
) -> RoomSpec:
    area = get_room_area(room_type, variation)
    min_w, min_h = get_room_min_dims(room_type)
    return RoomSpec(
        name=name,
        room_type=room_type,
        target_area=area,
        min_width=min_w,
        min_height=min_h,
        zone=zone_override or get_zone(room_type),
    )


def _build_social_specs(house_input, variation: str) -> list[RoomSpec]:
    specs: list[RoomSpec] = []

    if house_input.garage_spaces > 0:
        spaces = house_input.garage_spaces
        garage_type = "garage"
        if spaces == 1:
            min_w, min_h = 2.70, 5.00
            area = get_room_area("garage_space", variation)
        else:
            min_w = 5.20 if spaces == 2 else 2.70 * spaces
            min_h = 5.00
            area = get_room_area("garage_space", variation) * spaces
        specs.append(RoomSpec(
            name=f"Garagem ({spaces} vaga{'s' if spaces > 1 else ''})",
            room_type=garage_type,
            target_area=area,
            min_width=min_w,
            min_height=min_h,
            zone="social",
        ))

    social_map = [
        ("has_living_room", "Sala de Estar", "living_room"),
        ("has_dining_room", "Sala de Jantar", "dining_room"),
        ("has_office", "Escritório", "office"),
        ("has_balcony", "Varanda", "balcony"),
    ]
    for attr_name, label, room_type in social_map:
        if getattr(house_input, attr_name):
            specs.append(_new_spec(label, room_type, variation, "social"))

    return specs


def _build_service_specs(house_input, variation: str) -> list[RoomSpec]:
    specs: list[RoomSpec] = []
    service_map = [
        ("has_kitchen", "Cozinha", "kitchen"),
        ("has_laundry", "Área de Serviço", "laundry"),
        ("has_storage", "Depósito", "storage"),
        ("has_terrace", "Terraço", "terrace"),
    ]
    for attr_name, label, room_type in service_map:
        if getattr(house_input, attr_name):
            specs.append(_new_spec(label, room_type, variation, "service"))
    return specs


def _build_intimate_specs(house_input, variation: str) -> list[RoomSpec]:
    specs: list[RoomSpec] = []

    for i in range(house_input.suites):
        index = i + 1
        specs.append(_new_spec(f"Suíte {index}", "suite", variation, "intimate"))
        specs.append(_new_spec(f"Banheiro Suíte {index}", "bathroom_suite", variation, "intimate"))

    for i in range(house_input.bedrooms):
        specs.append(_new_spec(f"Quarto {i + 1}", "bedroom", variation, "intimate"))

    for i in range(house_input.bathrooms):
        label = "Banheiro Social" if i == 0 else f"Banheiro {i + 1}"
        specs.append(_new_spec(label, "bathroom", variation, "intimate"))

    return specs


def build_room_specs(house_input, variation: str) -> list[RoomSpec]:
    """Build the complete list of RoomSpec objects for the given variation."""
    specs: list[RoomSpec] = []
    specs.extend(_build_social_specs(house_input, variation))
    specs.extend(_build_service_specs(house_input, variation))
    specs.extend(_build_intimate_specs(house_input, variation))
    return specs


# ---------------------------------------------------------------------------
# Suite + en-suite pairing
# ---------------------------------------------------------------------------

def build_room_groups(specs: list[RoomSpec]) -> list[RoomGroup]:
    """
    Pair each suite with its corresponding en-suite bathroom.
    All remaining specs become singleton RoomGroups.
    """
    suites = [s for s in specs if s.room_type == "suite"]
    baths_suite = [s for s in specs if s.room_type == "bathroom_suite"]
    bedrooms = [s for s in specs if s.room_type == "bedroom"]
    bathrooms = [s for s in specs if s.room_type == "bathroom"]
    others = [s for s in specs if s.room_type not in ("suite", "bathroom_suite", "bedroom", "bathroom")]

    groups: list[RoomGroup] = []

    for i, suite in enumerate(suites):
        grp = RoomGroup(primary=suite)
        if i < len(baths_suite):
            grp.attached = [baths_suite[i]]
        groups.append(grp)

    for bedroom in bedrooms:
        groups.append(RoomGroup(primary=bedroom))

    for bath in bathrooms:
        groups.append(RoomGroup(primary=bath))

    for spec in others:
        groups.append(RoomGroup(primary=spec))

    return groups


# ---------------------------------------------------------------------------
# Adjacency-aware ordering: greedy nearest-neighbour
# ---------------------------------------------------------------------------

def sort_by_adjacency(groups: list[RoomGroup]) -> list[RoomGroup]:
    """
    Re-order groups so high-affinity rooms end up consecutive in the BSP tree.
    Uses a greedy nearest-neighbour heuristic on the adjacency matrix.
    """
    if len(groups) <= 1:
        return list(groups)

    def pair_score(a: RoomGroup, b: RoomGroup) -> int:
        return get_adjacency_score(a.primary.room_type, b.primary.room_type)

    remaining = list(groups)
    best_start = max(remaining, key=lambda g: sum(pair_score(g, o) for o in remaining if o is not g))
    ordered: list[RoomGroup] = [best_start]
    remaining.remove(best_start)

    while remaining:
        last = ordered[-1]
        nxt = max(remaining, key=lambda g, ref=last: pair_score(ref, g))
        ordered.append(nxt)
        remaining.remove(nxt)

    return ordered
