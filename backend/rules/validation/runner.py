"""
Ponto de entrada do sistema de validação — orquestra todos os validadores.
"""

from __future__ import annotations

from rules.validation.models import ValidationResult, ValidationReport
from rules.validation.connectivity import validate_connectivity
from rules.validation.dimensions import validate_dimensions
from rules.validation.openings import validate_doors, validate_windows
from rules.validation.zones import validate_zones, validate_norms, validate_comfort

# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def run_full_validation(
    floor_plan,
    house_input,
    planned_setbacks=None,
) -> "ValidationReport":
    """
    Executa todas as 38 verificações do Checklist Seção 19.
    Aceita tanto objetos Pydantic (FloorPlan) quanto dicts.
    planned_setbacks: SetbackInput or dict with front/back/left/right (used for J6).
    """

    def to_dict(obj):
        if isinstance(obj, dict):
            return obj
        if hasattr(obj, "model_dump"):
            return obj.model_dump()
        return dict(obj)

    rooms_raw = floor_plan.rooms if hasattr(floor_plan, "rooms") else floor_plan.get("rooms", [])
    elems_raw = floor_plan.elements if hasattr(floor_plan, "elements") else floor_plan.get("elements", [])

    rooms = [to_dict(r) for r in rooms_raw]
    elements = [to_dict(e) for e in elems_raw]

    terrain = {
        "width": getattr(floor_plan, "terrain_width", 0),
        "depth": getattr(floor_plan, "terrain_depth", 0),
    }
    # usable area: bounding box of placed rooms
    if rooms:
        xs = [r["x"] for r in rooms]
        ys = [r["y"] for r in rooms]
        xr = [r["x"] + r["width"] for r in rooms]
        yt = [r["y"] + r["height"] for r in rooms]
        usable = {
            "x": min(xs),
            "y": min(ys),
            "width": max(xr) - min(xs),
            "depth": max(yt) - min(ys),
        }
    else:
        usable = {"x": 0, "y": 0, "width": terrain["width"], "depth": terrain["depth"]}

    # Use PLANNED setbacks for J6 checks (window-to-boundary distance).
    # Computing from bounding box can be off by ~0.15 m due to snap_to_grid.
    if planned_setbacks is not None:
        if isinstance(planned_setbacks, dict):
            setbacks = planned_setbacks
        else:
            setbacks = {
                "front": getattr(planned_setbacks, "front", 4.0),
                "back":  getattr(planned_setbacks, "back",  1.5),
                "left":  getattr(planned_setbacks, "left",  1.5),
                "right": getattr(planned_setbacks, "right", 1.5),
            }
    else:
        setbacks = {
            "front": usable["y"],
            "back": max(0.0, terrain["depth"] - (usable["y"] + usable["depth"])),
            "left": usable["x"],
            "right": max(0.0, terrain["width"] - (usable["x"] + usable["width"])),
        }

    terrain_orientation = "north"  # default; can be overridden via floor_plan attribute
    if hasattr(floor_plan, "_terrain_orientation"):
        terrain_orientation = floor_plan._terrain_orientation

    report = ValidationReport()
    report.results.extend(validate_connectivity(rooms, elements))
    report.results.extend(validate_dimensions(rooms, house_input))
    report.results.extend(validate_doors(rooms, elements))
    report.results.extend(validate_windows(rooms, elements, usable, setbacks))
    report.results.extend(validate_zones(rooms, house_input, elements))
    report.results.extend(validate_norms(rooms, terrain, setbacks, usable))
    report.results.extend(validate_comfort(rooms, elements, usable, terrain_orientation))

    return report
