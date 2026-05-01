"""
DXF Builder — converte lista de PlacedRoom num documento DXF usando ezdxf.

Layers usadas:
  A-WALL       — contornos de paredes
  A-ROOM-FILL  — preenchimento de cômodos (HATCH colorido por zona)
  A-DOOR       — arcos de abertura de porta
  A-WINDOW     — linha de janela
  A-ANNO-TEXT  — labels de cômodos
  A-ANNO-DIMS  — cotas de dimensão
  A-TERRAIN    — limite do terreno
  A-SETBACK    — linha de recuo (tracejada)

Coordenadas em metros.
"""

from __future__ import annotations
import ezdxf
from ezdxf.document import Drawing
from ezdxf.layouts import Modelspace

from engine.room_placer import PlacedRoom
from engine.plan_geometry import PlacedElement
from rules.setbacks import UsableArea
from engine.dxf_builder.elements import (
    _get_color,
    _draw_terrain, _draw_setback,
    _draw_room_fill, _draw_room_walls, _draw_room_label,
    _draw_door, _draw_open_passage, _draw_window,
    _draw_fixture, _draw_terrain_dims,
    ROOM_COLORS, WALL_COLOR, TERRAIN_COLOR, SETBACK_COLOR, TEXT_COLOR, DIM_COLOR,
)


def build_dxf(
    terrain_width: float,
    terrain_depth: float,
    usable_area: UsableArea,
    rooms: list[PlacedRoom],
    elements: list[PlacedElement] | None = None,
    plan_title: str = "Planta Baixa",
) -> Drawing:
    doc = ezdxf.new("R2010")
    doc.header["$INSUNITS"] = 6  # meters
    doc.header["$MEASUREMENT"] = 1  # metric

    # ---- Setup layers ----
    doc.layers.add("A-TERRAIN", color=TERRAIN_COLOR)
    doc.layers.add("A-SETBACK", color=SETBACK_COLOR, linetype="DASHED")
    doc.layers.add("A-WALL", color=WALL_COLOR, lineweight=50)
    doc.layers.add("A-WALL-PATT", color=WALL_COLOR)
    doc.layers.add("A-ROOM-FILL", color=250)
    doc.layers.add("A-DOOR", color=3)
    doc.layers.add("A-WINDOW", color=5)
    doc.layers.add("A-FIXTURE", color=6)
    doc.layers.add("A-ANNO-TEXT", color=TEXT_COLOR)
    doc.layers.add("A-ANNO-DIMS", color=DIM_COLOR)

    # Ensure DASHED linetype is loaded
    if "DASHED" not in doc.linetypes:
        doc.linetypes.add("DASHED", pattern=[0.5, -0.25])

    msp = doc.modelspace()

    # Add dimension style
    dimstyle = doc.dimstyles.new("ARCH")
    dimstyle.dxf.dimscale = 1
    dimstyle.dxf.dimdec = 2
    dimstyle.dxf.dimtxt = 0.15
    dimstyle.dxf.dimasz = 0.1

    # ---- Terrain boundary ----
    _draw_terrain(msp, terrain_width, terrain_depth)

    # ---- Setback boundary ----
    _draw_setback(msp, usable_area)

    # ---- Rooms ----
    for room in rooms:
        _draw_room_fill(msp, room)
        _draw_room_walls(msp, room)
        _draw_room_label(msp, room)

    # ---- Architectural elements ----
    for e in elements or []:
        if e.category == "door":
            _draw_door(msp, e)
        elif e.category == "window":
            _draw_window(msp, e)
        elif e.category == "fixture":
            _draw_fixture(msp, e)

    # ---- Overall dimensions ----
    _draw_terrain_dims(msp, terrain_width, terrain_depth)

    # ---- Title ----
    msp.add_mtext(
        plan_title,
        dxfattribs={
            "layer": "A-ANNO-TEXT",
            "char_height": 0.3,
            "insert": (terrain_width / 2, -1.0),
            "attachment_point": 2,  # center top
            "color": TEXT_COLOR,
        },
    )

    return doc


