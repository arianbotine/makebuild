"""
Renderer — converte um documento DXF ou lista de cômodos em imagem PNG base64.

Dois modos:
  render_dxf_to_png_base64(doc)  — renderiza DXF via ezdxf.addons.drawing
  render_preview(...)            — desenho rápido via matplotlib com preview colorido
"""

from __future__ import annotations
import base64
import io
import math

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

import ezdxf
from ezdxf.addons.drawing import RenderContext, Frontend
from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
from ezdxf.addons.drawing.config import Configuration
from ezdxf.document import Drawing

from engine.room_placer import PlacedRoom
from engine.plan_geometry import PlacedElement
from rules.setbacks import UsableArea
from engine.renderer.elements import (
    _add_dim, _draw_north_arrow,
    _draw_door_element, _draw_open_passage_element, _draw_window_element,
    _draw_fixture_element,
)


def render_dxf_to_png_base64(doc: Drawing, dpi: int = 150) -> str:
    """
    Render a DXF document to a PNG image and return as base64 string.
    """
    fig, ax = plt.subplots(figsize=(12, 10), dpi=dpi)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.patch.set_facecolor("#FAFAF8")
    ax.set_facecolor("#FAFAF8")

    ctx = RenderContext(doc)
    backend = MatplotlibBackend(ax)
    config = Configuration.defaults()
    Frontend(ctx, backend, config=config).draw_layout(
        doc.modelspace(),
        finalize=True,
    )

    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=dpi, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)
    buf.seek(0)
    return base64.b64encode(buf.read()).decode("utf-8")


def render_preview(
    terrain_width: float,
    terrain_depth: float,
    usable_area: UsableArea,
    rooms: list[PlacedRoom],
    elements: list[PlacedElement] | None,
    variation_name: str,
    dpi: int = 120,
) -> str:
    """
    Render a high-quality annotated floor plan preview directly via matplotlib
    (bypasses DXF rendering pipeline for speed and visual quality).
    Returns base64-encoded PNG.
    """
    # Color map per room type
    FILL_COLORS = {
        "living_room": "#B8D8E8",
        "dining_room": "#C5DDE8",
        "bedroom": "#C8D8F0",
        "suite": "#B0C8F0",
        "bathroom": "#D8C8E8",
        "bathroom_suite": "#CCC0E0",
        "kitchen": "#FAE0B0",
        "laundry": "#FAE8C8",
        "garage": "#D0D0D0",
        "office": "#C8E8C8",
        "hallway": "#E8E8E0",
        "storage": "#E0D8C8",
        "balcony": "#C8E8E0",
        "terrace": "#C0E0D0",
        "default": "#F0F0F0",
    }
    WALL_COLOR = "#333333"
    TERRAIN_COLOR = "#888888"
    SETBACK_COLOR = "#AAAAAA"

    margin = max(terrain_width, terrain_depth) * 0.12
    fig_w = terrain_width + margin * 3
    fig_h = terrain_depth + margin * 3

    fig, ax = plt.subplots(figsize=(min(14, fig_w * 1.2), min(12, fig_h * 1.2)), dpi=dpi)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.patch.set_facecolor("#FAFAF8")
    ax.set_facecolor("#FAFAF8")

    # ---- Terrain ----
    terrain_rect = mpatches.Rectangle(
        (0, 0), terrain_width, terrain_depth,
        fill=False, edgecolor=TERRAIN_COLOR, linewidth=1.5, linestyle="--", zorder=1,
    )
    ax.add_patch(terrain_rect)

    # ---- Setback boundary ----
    sb_rect = mpatches.Rectangle(
        (usable_area.x, usable_area.y), usable_area.width, usable_area.depth,
        fill=False, edgecolor=SETBACK_COLOR, linewidth=0.8, linestyle=":", zorder=1,
    )
    ax.add_patch(sb_rect)

    # ---- Rooms ----
    for room in rooms:
        fc = FILL_COLORS.get(room.room_type, FILL_COLORS["default"])
        rect = mpatches.FancyBboxPatch(
            (room.x + 0.03, room.y + 0.03),
            room.width - 0.06,
            room.height - 0.06,
            boxstyle="square,pad=0",
            facecolor=fc,
            edgecolor=WALL_COLOR,
            linewidth=1.8,
            zorder=2,
        )
        ax.add_patch(rect)

        # Room label
        cx = room.x + room.width / 2
        cy = room.y + room.height / 2
        font_size = max(5, min(9, room.width * 3.5, room.height * 2.5))
        ax.text(
            cx, cy + 0.1, room.name,
            ha="center", va="center", fontsize=font_size,
            fontweight="bold", color="#222222", zorder=4,
            wrap=True,
        )
        ax.text(
            cx, cy - 0.2, f"{room.area:.1f} m²",
            ha="center", va="center", fontsize=max(4, font_size - 1.5),
            color="#555555", zorder=4,
        )

    # ---- Architectural elements ----
    for e in elements or []:
        if e.category == "door":
            _draw_door_element(ax, e)
        elif e.category == "window":
            _draw_window_element(ax, e)
        elif e.category == "fixture":
            _draw_fixture_element(ax, e)

    # ---- Dimension annotations ----
    _add_dim(ax, 0, -margin * 0.55, terrain_width, -margin * 0.55, terrain_width, "m")
    _add_dim(ax, terrain_width + margin * 0.55, 0, terrain_width + margin * 0.55, terrain_depth, terrain_depth, "m", vertical=True)

    # ---- North arrow ----
    _draw_north_arrow(ax, terrain_width + margin * 1.5, terrain_depth * 0.85, size=margin * 0.35)

    # ---- Title ----
    ax.set_title(
        f"Planta Baixa — {variation_name}",
        fontsize=11, fontweight="bold", color="#222222", pad=8,
    )

    ax.set_xlim(-margin, terrain_width + margin * 2.5)
    ax.set_ylim(-margin * 1.2, terrain_depth + margin * 1.2)

    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=dpi, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)
    buf.seek(0)
    return base64.b64encode(buf.read()).decode("utf-8")


