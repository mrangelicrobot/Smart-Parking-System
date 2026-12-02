"""
Parking lot rendering — draws the full lot: roads, sections, slots,
entrance/exit, and parked cars. Routed through a Camera (pan/zoom).

Reads state from the central ParkingState; never makes allocation
decisions (PROJECT_MASTER_GUIDE.md section 6).
"""

import pygame

from typing import Optional

from src.common.constants import (
    SEDAN, SUV, SPORT, VEHICLE_TYPES, SECTION_COLORS, TIER_FILL_COLORS,
    ROAD_COLOR, LANE_MARKING_COLOR, ENTRANCE_COLOR, BACKGROUND_COLOR,
    WINDOW_WIDTH, WINDOW_HEIGHT,
)
from src.common.state import ParkingState
from src.graphics.camera import Camera
from src.graphics.layout import (
    CELL_SIZE, COLS, ROWS, ROAD_COL, PANEL_LEFT,
    ENTRANCE_CELL, EXIT_CELL, SLOT_POSITIONS,
    pixel_pos, center_pixel,
)
from src.graphics.car import draw_car
from src.graphics.textures import (
    asphalt_surface, grass_surface, lamp_pool_surface)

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
    """Renders the parking lot onto a Pygame Surface through a camera."""

    def __init__(self, screen: pygame.Surface, camera: Optional[Camera] = None):
        self.screen = screen
        self.camera = camera or Camera(
            PANEL_LEFT, ROWS * CELL_SIZE, PANEL_LEFT, ROWS * CELL_SIZE)
        self.font_small = pygame.font.SysFont("consolas", 11)
        self.font_tiny = pygame.font.SysFont("consolas", 9)
        self.show_slot_ids = False
        # Pre-rendered surfaces (Phase 3 G2)
        self._asphalt = None
        self._grass = None
        self._bg = None
        self._build_surfaces()

    # ------------------------------------------------------------------
    def _build_surfaces(self) -> None:
        """Build the tiled texture surfaces and the static background once."""
        w, h = PANEL_LEFT, ROWS * CELL_SIZE
        self._asphalt = asphalt_surface(w, h, seed=7)
        self._grass = grass_surface(w, h, seed=13)
        # Static background: grass, roads, markings, sections, entrance/exit
        bg = self._grass.copy()
        self._draw_roads(bg)
        self._draw_sections(bg)
        self._draw_entrance_exit(bg)
        self._bg = bg

    # ------------------------------------------------------------------
    def draw(self, state: ParkingState, current_time: float,
             movers=None, highlight_slot: Optional[str] = None,
             light_level: float = 1.0) -> None:
        """Full redraw of the lot from the central state."""
        cam = self.camera
        self.screen.fill(BACKGROUND_COLOR)

        # The world is composed on a 1:1 surface each frame: the static
        # background (roads/sections/entrance) is pre-rendered, only the
        # dynamic slots/cars are redrawn. The camera then blits it with
        # pan/zoom applied.
        world = self._bg.copy()
        self._draw_slots(world, state, current_time)

        if movers:
            for mv in movers:
                mv.draw(world, light_level=light_level)

        if highlight_slot:
            self._draw_highlight(world, highlight_slot)

        zoom = cam.zoom
        if abs(zoom - 1.0) < 0.01:
            self.screen.blit(world, (-int(cam.x), -int(cam.y)))
        else:
            scaled = pygame.transform.smoothscale(
                world, (int(PANEL_LEFT * zoom), int(ROWS * CELL_SIZE * zoom)))
            self.screen.blit(scaled, (-int(cam.x * zoom), -int(cam.y * zoom)))

    # ------------------------------------------------------------------
    def _draw_highlight(self, world, slot_id: str) -> None:
        """Pulsing outline around the pinned/highlighted slot (G3)."""
        pos = SLOT_POSITIONS.get(slot_id)
        if not pos:
            return
        x, y = pixel_pos(*pos)
        import math, time as _t  # local: only used for the pulse
        pulse = 2 + int(2 * (1 + math.sin(_t.time() * 6)) / 2)
        rect = pygame.Rect(x - 3, y - 3, CELL_SIZE + 2, CELL_SIZE + 2)
        pygame.draw.rect(world, (255, 230, 90), rect, pulse)

    # ------------------------------------------------------------------
    def _draw_roads(self, surface: pygame.Surface) -> None:
        """Draw the road surfaces (asphalt texture) and white lane markings."""
        # Central vertical road
        road_rect = pygame.Rect(ROAD_COL * CELL_SIZE, 0,
                                CELL_SIZE, ROWS * CELL_SIZE)
        surface.blit(self._asphalt, road_rect, area=road_rect)
        # Top and bottom access roads
        top = pygame.Rect(0, 0, PANEL_LEFT, CELL_SIZE)
        bottom = pygame.Rect(0, (ROWS - 1) * CELL_SIZE, PANEL_LEFT, CELL_SIZE)
        surface.blit(self._asphalt, top, area=top)
        surface.blit(self._asphalt, bottom, area=bottom)

        # Lane markings (dashed) on the central road
        for y in range(0, ROWS * CELL_SIZE, 40):
            cx = ROAD_COL * CELL_SIZE + CELL_SIZE // 2
            pygame.draw.line(surface, LANE_MARKING_COLOR,
                             (cx - 4, y), (cx - 4, y + 20), 2)

    # ------------------------------------------------------------------
    def _draw_sections(self, surface: pygame.Surface) -> None:
        """Draw the three section borders in their category colors."""
        band_rows = {SEDAN: (1, 4), SUV: (6, 9), SPORT: (11, 14)}
        for section, (r0, r1) in band_rows.items():
            color = SECTION_COLORS[section]
            rect = pygame.Rect(3 * CELL_SIZE, r0 * CELL_SIZE,
                               (COLS - 6) * CELL_SIZE,
                               (r1 - r0 + 1) * CELL_SIZE)
            pygame.draw.rect(surface, color, rect, 3)

    # ------------------------------------------------------------------
    def _draw_slots(self, surface: pygame.Surface,
                    state: ParkingState, current_time: float) -> None:
        """Draw every slot: fill by tier/state, border by section."""
        for slot_id, (col, row) in SLOT_POSITIONS.items():
            slot = state.get_slot(slot_id)
            x, y = pixel_pos(col, row)
            # Painted-slot look: outer border + corner ticks (G2)
            outer = pygame.Rect(x, y, CELL_SIZE - 4, CELL_SIZE - 4)
            inner = outer.inflate(-8, -8)

            # Fill color: elapsed tier of occupant, or configured tier if free
            tier = state.slot_tier_fill(slot_id)
            fill = TIER_FILL_COLORS[tier]

            pygame.draw.rect(surface, fill, outer)
            pygame.draw.rect(surface, SECTION_COLORS[slot.section], outer, 2)
            pygame.draw.rect(surface, (120, 120, 120), inner, 1)
            # Corner ticks
            for cx1, cy1 in (outer.topleft, outer.topright,
                             outer.bottomleft, outer.bottomright):
                pygame.draw.circle(surface, (140, 140, 140),
                                   (int(cx1), int(cy1)), 2)

            if slot.occupied:
                # Draw the parked car inside the slot
                cx, cy = x + (CELL_SIZE - 4) // 2, y + (CELL_SIZE - 4) // 2
                vehicle = state.vehicles.get(slot.vehicle_id)
                color = vehicle_color(slot.vehicle_id)
                variant = vehicle.car_variant if vehicle else 0
                draw_car(surface, vehicle.vehicle_type if vehicle else SEDAN,
                         cx, cy, color=color, angle=90, scale=0.55,
                         variant=variant)
                if slot.is_overflow:
                    # overflow marker
                    pygame.draw.circle(surface, (255, 200, 0),
                                       (outer.right - 8, outer.top + 8), 4)

            if self.show_slot_ids:
                label = self.font_tiny.render(slot_id.split("-")[-1], True, (90, 90, 95))
                surface.blit(label, (x + 2, y + CELL_SIZE - 16))

    # ------------------------------------------------------------------
    def _draw_entrance_exit(self, surface: pygame.Surface) -> None:
        """Entrance (top) and exit (bottom) markers with striped barriers."""
        ex, ey = pixel_pos(*ENTRANCE_CELL)
        rect = pygame.Rect(ex, ey, CELL_SIZE, CELL_SIZE)
        self._draw_barrier(surface, rect, ENTRANCE_COLOR, horizontal=True)

        xx, xy = pixel_pos(*EXIT_CELL)
        rect = pygame.Rect(xx, xy, CELL_SIZE, CELL_SIZE)
        self._draw_barrier(surface, rect, (255, 120, 120), horizontal=True)

    def _draw_barrier(self, surface, rect, color, horizontal=True) -> None:
        """Striped boom barrier frame around the entrance/exit cell."""
        pygame.draw.rect(surface, color, rect, 3)
        # Diagonal hazard stripes along the top edge of the cell
        stripe_h = 6
        y0 = rect.top + 4
        for i, x0 in enumerate(range(rect.left + 4, rect.right - 12, 10)):
            c = (30, 30, 30) if i % 2 == 0 else color
            pygame.draw.line(surface, c, (x0, y0 + stripe_h),
                             (x0 + 8, y0), 4)
        label = self.font_small.render(
            "IN" if color == ENTRANCE_COLOR else "OUT", True, color)
        surface.blit(label, (rect.left + 6, rect.top + 14))

    # ------------------------------------------------------------------
    def _draw_entrance_marker(self, surface) -> None:
        """(kept for API compatibility; labels disabled to avoid clutter)"""
        pass

    # ------------------------------------------------------------------
    # Hit-testing (G3) — uses the camera inverse transform
    # ------------------------------------------------------------------
    def slot_at(self, world_xy) -> Optional[str]:
        """World-coordinate point -> slot_id under it, or None."""
        wx, wy = world_xy
        col, row = int(wx // CELL_SIZE), int(wy // CELL_SIZE)
        for slot_id, (c, r) in SLOT_POSITIONS.items():
            if (c, r) == (col, row):
                return slot_id
        return None

    def world_from_screen(self, screen_xy) -> tuple:
        return self.camera.unapply(screen_xy)
