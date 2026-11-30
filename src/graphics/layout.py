"""
Parking lot layout: grid coordinates, road cells, and slot positions.

Defines where every slot sits on the visual grid and which cells
are road vs wall.  Graphics and pathfinding both import from here.

Grid coordinate system:
  (0,0) = top-left cell of the game area
  x increases rightward, y increases downward

Layout (each cell = CELL_SIZE px):
  Row 0-1  : top margin / entrance road
  Row 2-5  : SEDAN section  (10 slots, 2 rows × 5 cols each side)
  Row 6    : internal road
  Row 7-10 : SUV section
  Row 11   : internal road
  Row 12-15: SPORT section
  Row 16   : bottom margin / exit road

  Columns: 0 = left wall, 1-5 = left slots, 6 = central road, 7-11 = right slots, 12 = right wall
"""

from typing import Dict, List, Set, Tuple
from src.common.constants import (
    SEDAN, SUV, SPORT, SHORT, MEDIUM, LONG,
    DURATION_TIERS, VEHICLE_TYPES, TIER_CAPACITY, WINDOW_WIDTH, WINDOW_HEIGHT,
)

# ── pixel dimensions ──────────────────────────────────────────────────────
CELL_SIZE = 50          # pixels per grid cell
COLS = 20               # grid columns
ROWS = 15               # grid rows

# Panel on the right: takes the remaining horizontal space
PANEL_LEFT = COLS * CELL_SIZE   # = 1000
PANEL_WIDTH = WINDOW_WIDTH - PANEL_LEFT   # = 200

# Entrance and exit cells (grid coords)
ENTRANCE_CELL: Tuple[int, int] = (10, 0)
EXIT_CELL: Tuple[int, int] = (10, ROWS - 1)

# Central driving lane (column 10)
ROAD_COL = 10

# ── slot grid layout ──────────────────────────────────────────────────────
# For each section: 5 slots on the left of ROAD_COL, 5 on the right
# Left  columns: 5-9  (closest to road first)
# Right columns: 11-15
#
# Section row bands (the driving-lane rows within each band):
#   SEDAN : rows 1-4   road row 0 and 5 (approach)
#   SUV   : rows 6-9   road row 5 and 10
#   SPORT : rows 11-14 road row 10 and ROWS-1

# Map (section, tier, slot_number) -> (grid_col, grid_row)
# Slots numbered 01-10 within each section, tiers SHORT 1-3, MEDIUM 1-4, LONG 1-3

def _build_slot_positions() -> Dict[str, Tuple[int, int]]:
    """
    Assign grid (col, row) positions to every slot_id.

    Left side : cols 4-8  (5 slots, indexed 0-4 from road outward)
    Right side: cols 12-16
    Section rows:
        SEDAN  row band y0=1
        SUV    row band y0=6
        SPORT  row band y0=11
    Within a band each tier gets one row: SHORT=y0, MEDIUM=y0+1, LONG=y0+2
    Left/right split: left holds slots 1-5, right holds 6-10
    """
    band_y0 = {SEDAN: 1, SUV: 6, SPORT: 11}
    tier_row_offset = {SHORT: 0, MEDIUM: 1, LONG: 2}

    positions: Dict[str, Tuple[int, int]] = {}
    for section in VEHICLE_TYPES:
        y0 = band_y0[section]
        slot_num = 0
        for tier in DURATION_TIERS:
            row = y0 + tier_row_offset[tier]
            for n in range(1, TIER_CAPACITY[tier] + 1):
                slot_num += 1
                slot_id = f"{section}-{tier}-{n:02d}"
                # Slots 1-5: left of road (col decreases from road)
                if slot_num <= 5:
                    col = ROAD_COL - 1 - (slot_num - 1)
                else:
                    col = ROAD_COL + 1 + (slot_num - 6)
                positions[slot_id] = (col, row)
    return positions


SLOT_POSITIONS: Dict[str, Tuple[int, int]] = _build_slot_positions()


def build_blocked_cells(occupied_slots: Set[str] = None) -> Set[Tuple[int, int]]:
    """
    Return the set of non-road cells for pathfinding.

    Slot cells are passable road-adjacent cells during path planning but the
    slot itself is a wall for the moving vehicle (it parks *at* the slot cell).
    For A* we block everything except the road column and the row approaching
    each occupied slot.
    """
    blocked: Set[Tuple[int, int]] = set()
    occupied = occupied_slots or set()

    for slot_id, (col, row) in SLOT_POSITIONS.items():
        if slot_id in occupied:
            blocked.add((col, row))

    return blocked


def access_cell(slot_id: str) -> Tuple[int, int]:
    """
    The road-adjacent cell a vehicle stops at before pulling into a slot.

    The access cell is on the main road column (ROAD_COL) in the same row
    as the slot.
    """
    _, row = SLOT_POSITIONS[slot_id]
    return (ROAD_COL, row)


def pixel_pos(col: int, row: int) -> Tuple[int, int]:
    """Convert grid (col, row) to top-left pixel (x, y)."""
    return col * CELL_SIZE, row * CELL_SIZE


def center_pixel(col: int, row: int) -> Tuple[int, int]:
    """Convert grid (col, row) to center pixel (x, y)."""
    return col * CELL_SIZE + CELL_SIZE // 2, row * CELL_SIZE + CELL_SIZE // 2
