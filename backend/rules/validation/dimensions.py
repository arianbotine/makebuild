"""Validações D1–D6 — Dimensionamento de cômodos (Seção 19.2)."""

from __future__ import annotations

from rules.room_sizes import MIN_AREAS, MIN_FRONT_DIMENSION, IDEAL_RATIOS, get_living_room_min_area
from rules.validation.models import ValidationResult, EPS, AREA_TOLERANCE

def validate_dimensions(rooms: list[dict], house_input) -> list[ValidationResult]:
    results: list[ValidationResult] = []

    total_bedrooms = getattr(house_input, "bedrooms", 0) + getattr(house_input, "suites", 0)
    habitables = ["bedroom", "suite", "bathroom", "bathroom_full", "bathroom_suite",
                  "bathroom_social", "kitchen", "living_room", "dining_room", "laundry", "office"]

    area_fails: list[str] = []
    dim_fails: list[str] = []
    ratio_warns: list[str] = []

    for r in rooms:
        rt = r.get("room_type", "")
        if rt not in habitables:
            continue

        w = r.get("width", 0)
        h = r.get("height", 0)
        area = w * h

        # Mínimo de área correto para sala de estar
        if rt == "living_room":
            min_a = get_living_room_min_area(total_bedrooms)
        else:
            min_a = MIN_AREAS.get(rt, 0)

        # D1 — Área mínima
        if min_a > 0 and area < min_a * AREA_TOLERANCE:
            area_fails.append(f"{r['name']} ({area:.1f}m² < {min_a}m²)")

        # D2 — Dimensão mínima de frente
        min_front = MIN_FRONT_DIMENSION.get(rt, 0)
        if min_front > 0 and min(w, h) < min_front * AREA_TOLERANCE:
            dim_fails.append(f"{r['name']} (frente {min(w,h):.2f}m < {min_front}m)")

        # D3 — Proporção L:C dentro dos limites da tabela 8.1
        if w > 0 and h > 0:
            ratio = w / h
            min_r, max_r = IDEAL_RATIOS.get(rt, (0.10, 10.0))
            if ratio < min_r - 0.05 or ratio > max_r + 0.05:
                ratio_warns.append(f"{r['name']} (ratio {ratio:.2f}, ideal [{min_r:.2f}–{max_r:.2f}])")

    if area_fails:
        results.append(ValidationResult("D1", "Dimensionamento", "Área mínima ABNT por cômodo", "FAIL", "; ".join(area_fails)))
    else:
        results.append(ValidationResult("D1", "Dimensionamento", "Áreas mínimas respeitadas", "PASS"))

    if dim_fails:
        results.append(ValidationResult("D2", "Dimensionamento", "Dimensão mínima de frente por cômodo", "FAIL", "; ".join(dim_fails)))
    else:
        results.append(ValidationResult("D2", "Dimensionamento", "Dimensões mínimas de frente respeitadas", "PASS"))

    if ratio_warns:
        results.append(ValidationResult("D3", "Dimensionamento", "Proporção L:C dentro da tabela 8.1", "WARN", "; ".join(ratio_warns)))
    else:
        results.append(ValidationResult("D3", "Dimensionamento", "Proporções adequadas", "PASS"))

    # D4 — Dormitório comporta cama + circulação de 0.60 m em 3 lados
    bed_fails: list[str] = []
    for r in rooms:
        rt = r.get("room_type", "")
        if rt not in ("bedroom", "suite"):
            continue
        w, h = r.get("width", 0), r.get("height", 0)
        bed_w, bed_h = (1.58, 2.00) if rt == "suite" else (1.40, 1.90)
        circ = 0.60
        needed_w = bed_h + circ * 2  # cama + circulação em lados largos
        needed_h = bed_w + circ        # cama + circulação à frente
        if w < needed_w - 0.10 and h < needed_h - 0.10:
            bed_fails.append(f"{r['name']} ({w:.1f}×{h:.1f}m)")

    if bed_fails:
        results.append(ValidationResult("D4", "Dimensionamento", "Dormitório comporta cama + 0.60 m de circulação", "WARN", "; ".join(bed_fails)))
    else:
        results.append(ValidationResult("D4", "Dimensionamento", "Dormitórios com espaço adequado para cama", "PASS"))

    # D5 — Sala de estar comporta sofá + TV com 2.0 m de distância
    living = next((r for r in rooms if r.get("room_type") == "living_room"), None)
    if living:
        w, h = living.get("width", 0), living.get("height", 0)
        sofa_w, tv_clearance = 2.20, 2.00
        fits = (w >= sofa_w + 0.45 and h >= tv_clearance + 0.40) or \
               (h >= sofa_w + 0.45 and w >= tv_clearance + 0.40)
        if not fits:
            results.append(ValidationResult("D5", "Dimensionamento", "Sala de estar: sofá + TV 2.0 m mínimo", "WARN", f"Sala {w:.1f}×{h:.1f}m pode ser insuficiente"))
        else:
            results.append(ValidationResult("D5", "Dimensionamento", "Sala de estar com layout sofá/TV viável", "PASS"))

    # D6 — Banheiro comporta bacia + pia + box com espaços mínimos
    bath_fails: list[str] = []
    for r in rooms:
        rt = r.get("room_type", "")
        if rt not in ("bathroom", "bathroom_full", "bathroom_suite"):
            continue
        w, h = r.get("width", 0), r.get("height", 0)
        min_bath_dim = 1.20
        if min(w, h) < min_bath_dim - EPS:
            bath_fails.append(f"{r['name']} ({w:.1f}×{h:.1f}m)")

    if bath_fails:
        results.append(ValidationResult("D6", "Dimensionamento", "Banheiro com espaço para peças sanitárias", "FAIL", "; ".join(bath_fails)))
    else:
        results.append(ValidationResult("D6", "Dimensionamento", "Banheiros com espaço adequado", "PASS"))

    return results


