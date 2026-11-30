"""
Parking lot rendering — draws the full lot: roads, sections, slots,
entrance/exit, and parked cars.

Reads state from the central ParkingState; never makes allocation
decisions (PROJECT_MASTER_GUIDE.md section 6).
"""

import pygame
from typing import Dict

from src.common.constants import (
    SEDAN, SUV, SPORT, VEHICLE_TYPES, SECTION_COLORS, TIER_FILL_COLORS,
    ROAD_COLOR, LANE_MARKING_COLOR, ENTRANCE_COLOR, BACKGROUND_COLOR,
    WINDOW_WIDTH, WINDOW_HEIGHT,
)
from src.common.state import ParkingState
from src.graphics.layout import (
    CELL_SIZE, COLS, ROWS, ROAD_COL, PANEL_LEFT,
    ENTRANCE_CELL, EXIT_CELL, SLOT_POSITIONS,
    pixel_pos, center_pixel,
)
from src.graphics.car import draw_car

# Per-vehicle paint colors (derived from vehicle_id so each car looks distinct)
_PALETTE = [
    (60, 120, 220), (60, 180, 80), (220, 70, 70), (200, 160, 40),
    (150, 90, 200), (90, 190, 200), (230, 140, 60), (120, 120, 130),
]


def vehicle_color(vehicle_id: str):
    """Deterministic distinct color per vehicle_id."""
    try:
        n = int(vehicle_id.replace("V", ""))
    except ValueError:
        n = abs(hash(vehicle_id))
    return _PALETTE[n % len(_PALETTE)]


class ParkingView:
    """Renders the parking lot onto a Pygame surface."""

    def __init__(self, screen: pygame.Surface):
        self.screen = screen
        self.font_small = pygame.font.SysFont("consolas", 11)
        self.font_tiny = pygame.font.SysFont("consolas", 9)

    # ------------------------------------------------------------------
    def draw(self, state: ParkingState, current_time: float) -> None:
        """Full redraw of the lot from the central state."""
        self.screen.fill(BACKGROUND_COLOR)
        self._draw_roads()
        self._draw_sections()
        self._draw_slots(state, current_time)
        self._draw_entrance_exit()
        self._draw_entrance_marker()

    # ------------------------------------------------------------------
    def _draw_roads(self) -> None:
        """Draw the dark road surface and white lane markings."""
        # Central vertical road
        road_rect = pygame.Rect(ROAD_COL * CELL_SIZE, 0,
                                CELL_SIZE, ROWS * CELL_SIZE)
        pygame.draw.rect(self.screen, ROAD_COLOR, road_rect)
        # Top and bottom access roads
        pygame.draw.rect(self.screen, ROAD_COLOR,
                         (0, 0, PANEL_LEFT, CELL_SIZE))
        pygame.draw.rect(self.screen, ROAD_COLOR,
                         (0, (ROWS - 1) * CELL_SIZE, PANEL_LEFT, CELL_SIZE))
        # Lane markings (dashed) on the central road
        for y in range(0, ROWS * CELL_SIZE, 40):
            cx = ROAD_COL * CELL_SIZE + CELL_SIZE // 2
            pygame.draw.line(self.screen, LANE_MARKING_COLOR,
                             (cx - 4, y), (cx - 4, y + 20), 2)

    def _draw_sections(self) -> None:
        """Draw the three section borders in their category colors."""
        band_rows = {SEDAN: (1, 4), SUV: (6, 9), SPORT: (11, 14)}
        for section, (r0, r1) in band_rows.items():
            color = SECTION_COLORS[section]
            rect = pygame.Rect(3 * CELL_SIZE, r0 * CELL_SIZE,
                               (COLS - 6) * CELL_SIZE,
                               (r1 - r0 + 1) * CELL_SIZE)
            pygame.draw.rect(self.screen, color, rect, 3)

    def _draw_slots(self, state: ParkingState, current_time: float) -> None:
        """Draw every slot: fill by tier/state, border by section."""
        for slot_id, (col, row) in SLOT_POSITIONS.items():
            slot = state.get_slot(slot_id)
            x, y = pixel_pos(col, row)
            rect = pygame.Rect(x, y, CELL_SIZE - 4, CELL_SIZE - 4)

            # Fill color: elapsed tier of occupant, or configured tier if free
            tier = state.slot_tier_fill(slot_id)
            fill = TIER_FILL_COLORS[tier]

            pygame.draw.rect(self.screen, fill, rect)
            pygame.draw.rect(self.screen,
                             SECTION_COLORS[slot.section], rect, 2)

            if slot.occupied:
                # Draw the parked car inside the slot
                cx, cy = x + (CELL_SIZE - 4) // 2, y + (CELL_SIZE - 4) // 2
                vehicle = state.vehicles.get(slot.vehicle_id)
                color = vehicle_color(slot.vehicle_id)
                draw_car(self.screen, vehicle.vehicle_type if vehicle else SEDAN,
                         cx, cy, color=color, angle=90, scale=0.55)
                if slot.is_overflow:
                    # overflow marker
                    pygame.draw.circle(self.screen, (255, 200, 0),
                                       (rect.right - 8, rect.top + 8), 4)

    def _draw_entrance_exit(self) -> None:
        """Entrance (top) and exit (bottom) markers."""
        ex, ey = pixel_pos(*ENTRANCE_CELL)
        pygame.draw.rect(self.screen, ENTRANCE_COLOR,
                         (ex, ey, CELL_SIZE, CELL_SIZE), 3)
        label = self.font_small.render("IN", True, ENTRANCE_COLOR)
        self.screen.blit(label, (ex + 6, ey + 14))

        xx, xy = pixel_pos(*EXIT_CELL)
        pygame.draw.rect(self.screen, (255, 120, 120),
                         (xx, xy, CELL_SIZE, CELL_SIZE), 3)
        label = self.font_small.render("OUT", True, (255, 120, 120))
        self.screen.blit(label, (xx + 4, xy + 14))

    def _draw_entrance_marker(self) -> None:
        """Small slot-id labels (only on wide screens)."""
        for slot_id, (col, row) in list(SLOT_POSITIONS.items())[:3]:
            pass  # labels disabled to avoid clutter
