"""Funções de desenho de elementos arquitetônicos para DXF (portas, janelas, esquadrias)."""

from __future__ import annotations
import math
import ezdxf
from ezdxf.layouts import Modelspace
from engine.plan_geometry import PlacedElement
from engine.room_placer import PlacedRoom
from rules.setbacks import UsableArea, WALL_THICKNESS

# Room type to fill color mapping (AutoCAD color index)
ROOM_COLORS: dict[str, int] = {
    "living_room": 150,    # light cyan
    "dining_room": 151,
    "bedroom": 170,        # light blue
    "suite": 171,
    "bathroom": 130,       # light magenta
    "bathroom_suite": 131,
    "kitchen": 40,         # light orange
    "laundry": 41,
    "garage": 8,           # gray
    "office": 80,          # light green
    "hallway": 9,          # light gray
    "storage": 20,
    "balcony": 100,        # light teal
    "terrace": 101,
    "default": 253,
}

WALL_COLOR = 7       # white/black
TERRAIN_COLOR = 8    # dark gray
SETBACK_COLOR = 253  # light gray
TEXT_COLOR = 7
DIM_COLOR = 2        # yellow


def _minor_ccw_arc_angles(a0: float, a1: float) -> tuple[float, float]:
    start = a0 % 360.0
    delta_ccw = (a1 - a0) % 360.0
    if delta_ccw <= 180.0:
        return start, start + delta_ccw

    alt_start = a1 % 360.0
    return alt_start, alt_start + (360.0 - delta_ccw)


def _door_open_vector(side: str, width: float, opens_inward: bool | None) -> tuple[float, float]:
    if side == "south":
        vx, vy = 0.0, width
    elif side == "north":
        vx, vy = 0.0, -width
    elif side == "west":
        vx, vy = width, 0.0
    else:
        vx, vy = -width, 0.0

    if opens_inward is False:
        return -vx, -vy
    return vx, vy


def _get_color(room_type: str) -> int:
    return ROOM_COLORS.get(room_type, ROOM_COLORS["default"])


def _draw_terrain(msp: Modelspace, w: float, d: float) -> None:
    pts = [(0, 0), (w, 0), (w, d), (0, d), (0, 0)]
    msp.add_lwpolyline(
        pts,
        dxfattribs={"layer": "A-TERRAIN", "lineweight": 30, "color": TERRAIN_COLOR},
    )


def _draw_setback(msp: Modelspace, ua: UsableArea) -> None:
    x, y, w, d = ua.x, ua.y, ua.width, ua.depth
    pts = [(x, y), (x + w, y), (x + w, y + d), (x, y + d), (x, y)]
    msp.add_lwpolyline(
        pts,
        dxfattribs={"layer": "A-SETBACK", "color": SETBACK_COLOR, "linetype": "DASHED"},
    )


def _draw_room_fill(msp: Modelspace, room: PlacedRoom) -> None:
    color = _get_color(room.room_type)
    hatch = msp.add_hatch(color=color, dxfattribs={"layer": "A-ROOM-FILL"})
    hatch.transparency = 0.7  # 70% transparent fill
    x, y, w, h = room.x, room.y, room.width, room.height
    pts = [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
    hatch.paths.add_polyline_path(pts, is_closed=True)


def _draw_room_walls(msp: Modelspace, room: PlacedRoom) -> None:
    t = WALL_THICKNESS
    x, y, w, h = room.x, room.y, room.width, room.height

    # Outer wall polyline
    pts = [(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y)]
    msp.add_lwpolyline(
        pts,
        dxfattribs={"layer": "A-WALL", "color": WALL_COLOR, "lineweight": 50},
    )

    # Wall hatch (cross-section fill) — draw a thick border effect
    hatch = msp.add_hatch(color=WALL_COLOR, dxfattribs={"layer": "A-WALL-PATT"})
    outer = [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
    inner = [
        (x + t, y + t),
        (x + w - t, y + t),
        (x + w - t, y + h - t),
        (x + t, y + h - t),
    ]
    hatch.paths.add_polyline_path(outer, is_closed=True)
    hatch.paths.add_polyline_path(inner, is_closed=True, flags=1)  # hole


def _draw_room_label(msp: Modelspace, room: PlacedRoom) -> None:
    cx = room.x + room.width / 2
    cy = room.y + room.height / 2

    char_h = min(0.25, room.width * 0.08, room.height * 0.08)
    char_h = max(char_h, 0.12)

    label = f"{room.name}\\P{room.area:.1f} m²"
    msp.add_mtext(
        label,
        dxfattribs={
            "layer": "A-ANNO-TEXT",
            "char_height": char_h,
            "insert": (cx, cy),
            "attachment_point": 5,  # middle center
            "color": TEXT_COLOR,
            "width": room.width * 0.85,
        },
    )


def _draw_door(msp: Modelspace, door: PlacedElement) -> None:
    """Draw a door line + swing arc using the planned wall side and swing direction."""
    if door.wall is None:
        return

    width = max(0.6, door.width)
    side = door.wall

    if door.subtype == "open_passage":
        _draw_open_passage(msp, door, width)
        return

    hinge_at_start = (door.swing or "ccw") == "ccw"

    if side in ("south", "north"):
        start = (door.x, door.y)
        end = (door.x + width, door.y)
    else:
        start = (door.x, door.y)
        end = (door.x, door.y + width)

    hinge = start if hinge_at_start else end
    closed = end if hinge_at_start else start

    ovx, ovy = _door_open_vector(side, width, door.opens_inward)
    open_pt = (hinge[0] + ovx, hinge[1] + ovy)

    msp.add_line(
        hinge,
        closed,
        dxfattribs={"layer": "A-DOOR", "color": 3, "lineweight": 20},
    )

    a0 = math.degrees(math.atan2(closed[1] - hinge[1], closed[0] - hinge[0]))
    a1 = math.degrees(math.atan2(open_pt[1] - hinge[1], open_pt[0] - hinge[0]))
    start_angle, end_angle = _minor_ccw_arc_angles(a0, a1)

    msp.add_arc(
        center=hinge,
        radius=width,
        start_angle=start_angle % 360.0,
        end_angle=end_angle % 360.0,
        dxfattribs={"layer": "A-DOOR", "color": 3},
    )


def _draw_open_passage(msp: Modelspace, door: PlacedElement, width: float) -> None:
    side = door.wall
    jamb = 0.12

    if side in ("south", "north"):
        x0, x1 = door.x, door.x + width
        y = door.y
        inward = 1 if side == "south" else -1
        msp.add_line((x0, y), (x0, y + inward * jamb), dxfattribs={"layer": "A-DOOR", "color": 3})
        msp.add_line((x1, y), (x1, y + inward * jamb), dxfattribs={"layer": "A-DOOR", "color": 3})
        msp.add_line((x0, y), (x1, y), dxfattribs={"layer": "A-DOOR", "color": 3, "linetype": "DASHED"})
        return

    y0, y1 = door.y, door.y + width
    x = door.x
    inward = 1 if side == "west" else -1
    msp.add_line((x, y0), (x + inward * jamb, y0), dxfattribs={"layer": "A-DOOR", "color": 3})
    msp.add_line((x, y1), (x + inward * jamb, y1), dxfattribs={"layer": "A-DOOR", "color": 3})
    msp.add_line((x, y0), (x, y1), dxfattribs={"layer": "A-DOOR", "color": 3, "linetype": "DASHED"})


def _draw_window(msp: Modelspace, window: PlacedElement) -> None:
    if window.wall is None:
        return

    lw = 40
    if window.wall in ("north", "south"):
        p1 = (window.x, window.y)
        p2 = (window.x + window.width, window.y)
    else:
        p1 = (window.x, window.y)
        p2 = (window.x, window.y + window.width)

    msp.add_line(p1, p2, dxfattribs={"layer": "A-WINDOW", "color": 5, "lineweight": lw})


def _draw_fixture(msp: Modelspace, fx: PlacedElement) -> None:
    dispatch = {
        "toilet": _draw_fixture_toilet,
        "shower": _draw_fixture_shower,
        "sink_bath": _draw_fixture_sink,
        "sink_kitchen": _draw_fixture_sink,
        "sink_utility": _draw_fixture_sink,
        "stove": _draw_fixture_stove,
        "washer": _draw_fixture_washer,
        "sofa": _draw_fixture_sofa,
        "bed": _draw_fixture_bed,
        "wardrobe": _draw_fixture_wardrobe,
        "desk": _draw_fixture_desk,
        "dining_table": _draw_fixture_dining_table,
        "coffee_table": _draw_fixture_coffee_table,
        "tv_panel": _draw_fixture_tv_panel,
    }
    drawer = dispatch.get(fx.subtype, _draw_fixture_generic)
    drawer(msp, fx)


def _fixture_rect(msp: Modelspace, x: float, y: float, w: float, h: float) -> None:
    msp.add_lwpolyline(
        [(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y)],
        dxfattribs={"layer": "A-FIXTURE", "color": 6},
    )


def _draw_fixture_toilet(msp: Modelspace, fx: PlacedElement) -> None:
    x, y, w, h = fx.x, fx.y, fx.width, fx.height
    msp.add_circle(
        center=(x + w * 0.5, y + h * 0.55),
        radius=min(w, h) * 0.33,
        dxfattribs={"layer": "A-FIXTURE", "color": 6},
    )
    _fixture_rect(msp, x + w * 0.22, y + h * 0.05, w * 0.56, h * 0.22)


def _draw_fixture_shower(msp: Modelspace, fx: PlacedElement) -> None:
    x, y, w, h = fx.x, fx.y, fx.width, fx.height
    _fixture_rect(msp, x, y, w, h)
    msp.add_line((x, y), (x + w, y + h), dxfattribs={"layer": "A-FIXTURE", "color": 6})
    msp.add_line((x + w, y), (x, y + h), dxfattribs={"layer": "A-FIXTURE", "color": 6})


def _draw_fixture_sink(msp: Modelspace, fx: PlacedElement) -> None:
    x, y, w, h = fx.x, fx.y, fx.width, fx.height
    _fixture_rect(msp, x, y, w, h)
    msp.add_circle(
        center=(x + w * 0.5, y + h * 0.5),
        radius=min(w, h) * 0.12,
        dxfattribs={"layer": "A-FIXTURE", "color": 6},
    )


def _draw_fixture_stove(msp: Modelspace, fx: PlacedElement) -> None:
    x, y, w, h = fx.x, fx.y, fx.width, fx.height
    _fixture_rect(msp, x, y, w, h)
    for ix in (0.3, 0.7):
        for iy in (0.3, 0.7):
            msp.add_circle(
                center=(x + w * ix, y + h * iy),
                radius=min(w, h) * 0.08,
                dxfattribs={"layer": "A-FIXTURE", "color": 6},
            )


def _draw_fixture_washer(msp: Modelspace, fx: PlacedElement) -> None:
    x, y, w, h = fx.x, fx.y, fx.width, fx.height
    _fixture_rect(msp, x, y, w, h)
    msp.add_circle(
        center=(x + w * 0.5, y + h * 0.55),
        radius=min(w, h) * 0.22,
        dxfattribs={"layer": "A-FIXTURE", "color": 6},
    )


def _draw_fixture_sofa(msp: Modelspace, fx: PlacedElement) -> None:
    x, y, w, h = fx.x, fx.y, fx.width, fx.height
    _fixture_rect(msp, x, y, w, h)
    msp.add_line((x + w * 0.08, y + h * 0.82), (x + w * 0.92, y + h * 0.82), dxfattribs={"layer": "A-FIXTURE", "color": 6})


def _draw_fixture_bed(msp: Modelspace, fx: PlacedElement) -> None:
    x, y, w, h = fx.x, fx.y, fx.width, fx.height
    _fixture_rect(msp, x, y, w, h)
    _fixture_rect(msp, x + w * 0.08, y + h * 0.68, w * 0.34, h * 0.20)
    _fixture_rect(msp, x + w * 0.58, y + h * 0.68, w * 0.34, h * 0.20)


def _draw_fixture_wardrobe(msp: Modelspace, fx: PlacedElement) -> None:
    x, y, w, h = fx.x, fx.y, fx.width, fx.height
    _fixture_rect(msp, x, y, w, h)
    msp.add_line((x + w * 0.33, y), (x + w * 0.33, y + h), dxfattribs={"layer": "A-FIXTURE", "color": 6})
    msp.add_line((x + w * 0.66, y), (x + w * 0.66, y + h), dxfattribs={"layer": "A-FIXTURE", "color": 6})


def _draw_fixture_desk(msp: Modelspace, fx: PlacedElement) -> None:
    x, y, w, h = fx.x, fx.y, fx.width, fx.height
    _fixture_rect(msp, x, y, w, h)
    msp.add_circle(
        center=(x + w * 0.5, y - h * 0.15),
        radius=min(w, h) * 0.18,
        dxfattribs={"layer": "A-FIXTURE", "color": 6},
    )


def _draw_fixture_dining_table(msp: Modelspace, fx: PlacedElement) -> None:
    x, y, w, h = fx.x, fx.y, fx.width, fx.height
    _fixture_rect(msp, x, y, w, h)
    for px, py in ((0.2, 0.5), (0.8, 0.5), (0.5, 0.2), (0.5, 0.8)):
        msp.add_circle(
            center=(x + w * px, y + h * py),
            radius=min(w, h) * 0.08,
            dxfattribs={"layer": "A-FIXTURE", "color": 6},
        )


def _draw_fixture_coffee_table(msp: Modelspace, fx: PlacedElement) -> None:
    x, y, w, h = fx.x, fx.y, fx.width, fx.height
    msp.add_ellipse(
        center=(x + w * 0.5, y + h * 0.5),
        major_axis=(w * 0.5, 0),
        ratio=max(0.15, min(1.0, h / max(w, 1e-6))),
        dxfattribs={"layer": "A-FIXTURE", "color": 6},
    )


def _draw_fixture_tv_panel(msp: Modelspace, fx: PlacedElement) -> None:
    x, y, w, h = fx.x, fx.y, fx.width, fx.height
    _fixture_rect(msp, x, y, w, h)
    msp.add_line((x + w * 0.15, y + h * 0.5), (x + w * 0.85, y + h * 0.5), dxfattribs={"layer": "A-FIXTURE", "color": 6})


def _draw_fixture_generic(msp: Modelspace, fx: PlacedElement) -> None:
    _fixture_rect(msp, fx.x, fx.y, fx.width, fx.height)


def _draw_terrain_dims(msp: Modelspace, w: float, d: float) -> None:
    """Add linear dimension annotations for terrain width and depth."""
    offset = 0.8

    # Width dimension (bottom)
    msp.add_linear_dim(
        base=(w / 2, -(offset + 0.3)),
        p1=(0, -offset * 0.5),
        p2=(w, -offset * 0.5),
        dimstyle="ARCH",
        dxfattribs={"layer": "A-ANNO-DIMS", "color": DIM_COLOR},
    ).render()

    # Depth dimension (right)
    msp.add_linear_dim(
        base=(w + offset + 0.3, d / 2),
        p1=(w + offset * 0.5, 0),
        p2=(w + offset * 0.5, d),
        angle=90,
        dimstyle="ARCH",
        dxfattribs={"layer": "A-ANNO-DIMS", "color": DIM_COLOR},
    ).render()
