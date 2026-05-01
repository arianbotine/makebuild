"""
Floor Plan Engine — orchestrates room placement, DXF building, and rendering.
"""

from __future__ import annotations
import io
import uuid

from models.inputs import GenerationRequest
from models.outputs import FloorPlan, GenerationResponse, Room, ArchitecturalElement, ValidationCheck, ValidationReport
from rules.setbacks import compute_usable_area, validate_setbacks
from rules.validation import run_full_validation
from engine.room_placer import place_rooms, PlacedRoom
from engine.room_specs import VARIATION_NAMES
from engine.elements_planner import plan_architectural_elements
from engine.dxf_builder import build_dxf
from engine.renderer import render_preview

VARIATIONS = ["compact", "standard", "spacious"]

# In-memory store: plan_id -> DXF bytes
_dxf_store: dict[str, bytes] = {}


def generate_plans(request: GenerationRequest, request_id: str) -> GenerationResponse:
    terrain = request.terrain
    house = request.house
    sb = request.setbacks

    all_warnings = validate_setbacks(
        terrain.width, terrain.depth, sb.front, sb.back, sb.left, sb.right
    )

    usable = compute_usable_area(
        terrain.width, terrain.depth, sb.front, sb.back, sb.left, sb.right
    )

    plans: list[FloorPlan] = []

    for variation in VARIATIONS:
        plan_id = str(uuid.uuid4())
        placed, placement_warnings = place_rooms(house, usable, variation)
        elements, element_warnings = plan_architectural_elements(placed, usable)
        warnings = all_warnings + placement_warnings + element_warnings

        # Build DXF
        var_name, var_desc = VARIATION_NAMES[variation]
        doc = build_dxf(
            terrain_width=terrain.width,
            terrain_depth=terrain.depth,
            usable_area=usable,
            rooms=placed,
            elements=elements,
            plan_title=f"Planta Baixa — {var_name}",
        )

        # Serialize DXF to bytes for later download
        dxf_buf = io.StringIO()
        doc.write(dxf_buf)
        _dxf_store[plan_id] = dxf_buf.getvalue().encode("utf-8")

        # Render preview PNG
        png_b64 = render_preview(
            terrain_width=terrain.width,
            terrain_depth=terrain.depth,
            usable_area=usable,
            rooms=placed,
            elements=elements,
            variation_name=var_name,
        )

        # Convert PlacedRoom -> output Room
        output_rooms = [
            Room(
                name=r.name,
                room_type=r.room_type,
                x=r.x,
                y=r.y,
                width=r.width,
                height=r.height,
            )
            for r in placed
        ]

        output_elements = [
            ArchitecturalElement(
                id=e.id,
                category=e.category,
                subtype=e.subtype,
                room_name=e.room_name,
                x=e.x,
                y=e.y,
                width=e.width,
                height=e.height,
                wall=e.wall,
                rotation=e.rotation,
                swing=e.swing,
                opens_inward=e.opens_inward,
            )
            for e in elements
        ]

        total_area = round(sum(r.area for r in placed), 2)

        floor_plan_obj = FloorPlan(
            id=plan_id,
            variation=variation,
            variation_description=var_desc,
            rooms=output_rooms,
            elements=output_elements,
            total_area=total_area,
            usable_area=round(usable.area, 2),
            terrain_width=terrain.width,
            terrain_depth=terrain.depth,
            png_base64=png_b64,
            warnings=list(set(warnings)),
        )

        validation_report = run_full_validation(floor_plan_obj, house, sb)
        floor_plan_obj.validation = ValidationReport(
            checks=[
                ValidationCheck(
                    check_id=r.check_id,
                    category=r.category,
                    description=r.description,
                    severity=r.severity,
                    detail=r.detail,
                )
                for r in validation_report.results
            ]
        )

        plans.append(floor_plan_obj)

    return GenerationResponse(plans=plans, request_id=request_id)


def get_dxf_bytes(plan_id: str) -> bytes | None:
    return _dxf_store.get(plan_id)
