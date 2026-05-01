"""Funções de desenho de elementos arquitetônicos para a previsualização PNG (matplotlib)."""

from __future__ import annotations
import math
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from engine.plan_geometry import PlacedElement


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

def _add_dim(ax, x1, y1, x2, y2, value, unit, vertical=False):
    """Draw a simple dimension line with text."""
    ax.annotate(
        "",
        xy=(x2, y2), xytext=(x1, y1),
        arrowprops={"arrowstyle": "<->", "color": "#555555", "lw": 0.8},
    )
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    rot = 90 if vertical else 0
    offset = (-0.25 if vertical else 0, 0.2 if not vertical else 0)
    ax.text(
        mx + offset[0], my + offset[1],
        f"{value:.2f} {unit}",
        ha="center", va="center", fontsize=7,
        color="#555555", rotation=rot,
    )


def _draw_north_arrow(ax, cx, cy, size=0.5):
    """Draw a north arrow indicator."""
    ax.annotate(
        "N",
        xy=(cx, cy + size), xytext=(cx, cy),
        fontsize=9, fontweight="bold", color="#333333",
        ha="center", va="center",
        arrowprops={"arrowstyle": "-|>", "color": "#333333", "lw": 1.5},
    )
    circle = mpatches.Circle((cx, cy), size * 1.4, fill=False, edgecolor="#333333", linewidth=0.8)
    ax.add_patch(circle)


def _draw_door_element(ax, door: PlacedElement) -> None:
    if door.wall is None:
        return

    w = max(0.6, door.width)
    side = door.wall

    if door.subtype == "open_passage":
        _draw_open_passage_element(ax, door, w)
        return

    hinge_at_start = (door.swing or "ccw") == "ccw"

    if side in ("south", "north"):
        start = (door.x, door.y)
        end = (door.x + w, door.y)
    else:
        start = (door.x, door.y)
        end = (door.x, door.y + w)

    hinge = start if hinge_at_start else end
    closed = end if hinge_at_start else start

    ovx, ovy = _door_open_vector(side, w, door.opens_inward)
    open_pt = (hinge[0] + ovx, hinge[1] + ovy)

    ax.plot([hinge[0], closed[0]], [hinge[1], closed[1]], color="#1E88E5", linewidth=1.0, zorder=5)

    a0 = math.degrees(math.atan2(closed[1] - hinge[1], closed[0] - hinge[0]))
    a1 = math.degrees(math.atan2(open_pt[1] - hinge[1], open_pt[0] - hinge[0]))
    theta1, theta2 = _minor_ccw_arc_angles(a0, a1)

    arc = mpatches.Arc(
        hinge,
        width=2 * w,
        height=2 * w,
        angle=0,
        theta1=theta1,
        theta2=theta2,
        edgecolor="#1E88E5",
        linewidth=0.9,
        alpha=0.9,
        zorder=5,
    )
    ax.add_patch(arc)


def _draw_open_passage_element(ax, door: PlacedElement, w: float) -> None:
    if door.wall is None:
        return

    jamb = 0.12
    color = "#1E88E5"

    if door.wall in ("south", "north"):
        x0 = door.x
        x1 = door.x + w
        y = door.y
        inward = 1 if door.wall == "south" else -1
        ax.plot([x0, x0], [y, y + inward * jamb], color=color, linewidth=1.1, zorder=6)
        ax.plot([x1, x1], [y, y + inward * jamb], color=color, linewidth=1.1, zorder=6)
        ax.plot([x0, x1], [y, y], color=color, linewidth=1.0, linestyle="--", zorder=6)
        return

    y0 = door.y
    y1 = door.y + w
    x = door.x
    inward = 1 if door.wall == "west" else -1
    ax.plot([x, x + inward * jamb], [y0, y0], color=color, linewidth=1.1, zorder=6)
    ax.plot([x, x + inward * jamb], [y1, y1], color=color, linewidth=1.1, zorder=6)
    ax.plot([x, x], [y0, y1], color=color, linewidth=1.0, linestyle="--", zorder=6)


def _draw_window_element(ax, window: PlacedElement) -> None:
    if window.wall is None:
        return

    if window.wall in ("north", "south"):
        x0, y0 = window.x, window.y
        x1, y1 = window.x + window.width, window.y
    else:
        x0, y0 = window.x, window.y
        x1, y1 = window.x, window.y + window.width

    ax.plot([x0, x1], [y0, y1], color="#00ACC1", linewidth=2.0, zorder=6)


def _draw_fixture_element(ax, fx: PlacedElement) -> None:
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
    drawer(ax, fx)


def _fixture_rect(ax, x: float, y: float, w: float, h: float) -> mpatches.Rectangle:
    rect = mpatches.Rectangle((x, y), w, h, facecolor="none", edgecolor="#6D4C41", linewidth=0.9, zorder=6)
    ax.add_patch(rect)
    return rect


def _draw_fixture_toilet(ax, fx: PlacedElement) -> None:
    x, y, w, h = fx.x, fx.y, fx.width, fx.height
    bowl = mpatches.Ellipse((x + w * 0.5, y + h * 0.55), w * 0.6, h * 0.65,
                            facecolor="none", edgecolor="#6D4C41", linewidth=0.9, zorder=6)
    tank = mpatches.Rectangle((x + w * 0.22, y + h * 0.05), w * 0.56, h * 0.22,
                              facecolor="none", edgecolor="#6D4C41", linewidth=0.9, zorder=6)
    ax.add_patch(bowl)
    ax.add_patch(tank)


def _draw_fixture_shower(ax, fx: PlacedElement) -> None:
    x, y, w, h = fx.x, fx.y, fx.width, fx.height
    _fixture_rect(ax, x, y, w, h)
    ax.plot([x, x + w], [y, y + h], color="#6D4C41", linewidth=0.8, zorder=6)
    ax.plot([x + w, x], [y, y + h], color="#6D4C41", linewidth=0.8, zorder=6)


def _draw_fixture_sink(ax, fx: PlacedElement) -> None:
    x, y, w, h = fx.x, fx.y, fx.width, fx.height
    _fixture_rect(ax, x, y, w, h)
    drain = mpatches.Circle((x + w * 0.5, y + h * 0.5), radius=min(w, h) * 0.11,
                            facecolor="none", edgecolor="#6D4C41", linewidth=0.8, zorder=6)
    ax.add_patch(drain)


def _draw_fixture_stove(ax, fx: PlacedElement) -> None:
    x, y, w, h = fx.x, fx.y, fx.width, fx.height
    _fixture_rect(ax, x, y, w, h)
    for ix in (0.3, 0.7):
        for iy in (0.3, 0.7):
            burner = mpatches.Circle((x + w * ix, y + h * iy), radius=min(w, h) * 0.08,
                                     facecolor="none", edgecolor="#6D4C41", linewidth=0.7, zorder=6)
            ax.add_patch(burner)


def _draw_fixture_washer(ax, fx: PlacedElement) -> None:
    x, y, w, h = fx.x, fx.y, fx.width, fx.height
    _fixture_rect(ax, x, y, w, h)
    drum = mpatches.Circle((x + w * 0.5, y + h * 0.55), radius=min(w, h) * 0.22,
                           facecolor="none", edgecolor="#6D4C41", linewidth=0.8, zorder=6)
    ax.add_patch(drum)


def _draw_fixture_sofa(ax, fx: PlacedElement) -> None:
    x, y, w, h = fx.x, fx.y, fx.width, fx.height
    _fixture_rect(ax, x, y, w, h)
    ax.plot([x + w * 0.08, x + w * 0.92], [y + h * 0.82, y + h * 0.82], color="#6D4C41", linewidth=0.8, zorder=6)


def _draw_fixture_bed(ax, fx: PlacedElement) -> None:
    x, y, w, h = fx.x, fx.y, fx.width, fx.height
    _fixture_rect(ax, x, y, w, h)
    _fixture_rect(ax, x + w * 0.08, y + h * 0.68, w * 0.34, h * 0.20)
    _fixture_rect(ax, x + w * 0.58, y + h * 0.68, w * 0.34, h * 0.20)


def _draw_fixture_wardrobe(ax, fx: PlacedElement) -> None:
    x, y, w, h = fx.x, fx.y, fx.width, fx.height
    _fixture_rect(ax, x, y, w, h)
    ax.plot([x + w * 0.33, x + w * 0.33], [y, y + h], color="#6D4C41", linewidth=0.8, zorder=6)
    ax.plot([x + w * 0.66, x + w * 0.66], [y, y + h], color="#6D4C41", linewidth=0.8, zorder=6)


def _draw_fixture_desk(ax, fx: PlacedElement) -> None:
    x, y, w, h = fx.x, fx.y, fx.width, fx.height
    _fixture_rect(ax, x, y, w, h)
    chair = mpatches.Circle((x + w * 0.5, y - h * 0.15), radius=min(w, h) * 0.18,
                            facecolor="none", edgecolor="#6D4C41", linewidth=0.8, zorder=6)
    ax.add_patch(chair)


def _draw_fixture_dining_table(ax, fx: PlacedElement) -> None:
    x, y, w, h = fx.x, fx.y, fx.width, fx.height
    _fixture_rect(ax, x, y, w, h)
    for px, py in ((0.2, 0.5), (0.8, 0.5), (0.5, 0.2), (0.5, 0.8)):
        chair = mpatches.Circle((x + w * px, y + h * py), radius=min(w, h) * 0.08,
                                facecolor="none", edgecolor="#6D4C41", linewidth=0.7, zorder=6)
        ax.add_patch(chair)


def _draw_fixture_coffee_table(ax, fx: PlacedElement) -> None:
    x, y, w, h = fx.x, fx.y, fx.width, fx.height
    table = mpatches.Ellipse((x + w * 0.5, y + h * 0.5), w * 0.9, h * 0.9,
                             facecolor="none", edgecolor="#6D4C41", linewidth=0.9, zorder=6)
    ax.add_patch(table)


def _draw_fixture_tv_panel(ax, fx: PlacedElement) -> None:
    x, y, w, h = fx.x, fx.y, fx.width, fx.height
    _fixture_rect(ax, x, y, w, h)
    ax.plot([x + w * 0.15, x + w * 0.85], [y + h * 0.5, y + h * 0.5], color="#6D4C41", linewidth=0.8, zorder=6)


def _draw_fixture_generic(ax, fx: PlacedElement) -> None:
    _fixture_rect(ax, fx.x, fx.y, fx.width, fx.height)
