"""
Room Placer — posicionamento BSP de cômodos.

Uso:
    from engine.room_placer import place_rooms, PlacedRoom
"""

from engine.room_placer.types import PlacedRoom, Rect, GroupSplit
from engine.room_placer.layouts import place_rooms

__all__ = ["PlacedRoom", "Rect", "GroupSplit", "place_rooms"]
