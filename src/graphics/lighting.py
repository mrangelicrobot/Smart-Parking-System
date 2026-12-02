"""
Day/night cycle lighting (G5).

A global time-of-day parameter t in [0, 24) hours drives a tint
overlay (dawn -> day -> dusk -> night), street-lamp light pools, and
car headlight cones. The view composes these on top of the world
surface; the cycle completes in CYCLE_SECONDS of demo time by default.

Public API:
  Lighting(cycle_seconds)
  l.update(dt)
  l.tint_surface(width, height)  -> per-pixel-alpha overlay
  l.headlights_on -> bool
  l.is_night -> bool
  l.apply(surface)  -> tint the composed world in place
"""

import math
from typing import List, Tuple

import pygame

from src.graphics.layout import ROAD_COL, CELL_SIZE as CELL

# Cycle length in demo seconds (24h of "day" compressed)
CYCLE_SECONDS = 120.0

# Keyframes: (hour, RGB tint multiplier 0..1 per channel)
_KEYFRAMES = [
    (0.0,  (0.45, 0.47, 0.62)),   # night: cool blue darkness
    (5.0,  (0.45, 0.47, 0.62)),   # still night
    (7.0,  (0.95, 0.85, 0.80)),   # dawn: warm
    (9.0,  (1.0, 1.0, 1.0)),      # day
    (17.0, (1.0, 1.0, 1.0)),      # day
    (19.0, (0.95, 0.78, 0.68)),   # dusk: orange
    (21.0, (0.45, 0.47, 0.62)),   # night
    (24.0, (0.45, 0.47, 0.62)),   # wrap
]

# Street-lamp positions (world pixels, x, y) — spread along the road
LAMP_POSITIONS = [
    (ROAD_COL * CELL + 25, 150),
    (ROAD_COL * CELL + 25, 400),
    (ROAD_COL * CELL + 25, 650),
]


class Lighting:
    """Time-of-day tint overlay plus night-light extras."""

    def __init__(self, cycle_seconds: float = CYCLE_SECONDS,
                 start_hour: float = 9.0):
        self.cycle_seconds = max(1.0, cycle_seconds)
        self.hour = start_hour % 24.0
        # hours advanced per demo second
        self._rate = 24.0 / self.cycle_seconds

    # ------------------------------------------------------------------
    def update(self, dt: float) -> None:
        """Advance the time of day by dt demo seconds."""
        self.hour = (self.hour + dt * self._rate) % 24.0

    # ------------------------------------------------------------------
    def _multiplier(self) -> Tuple[float, float, float]:
        """Interpolated per-channel tint multiplier at the current hour."""
        h = self.hour
        for (h0, m0), (h1, m1) in zip(_KEYFRAMES, _KEYFRAMES[1:]):
            if h0 <= h <= h1:
                span = (h1 - h0) or 1.0
                t = (h - h0) / span
                # smoothstep for gentler transitions
                t = t * t * (3 - 2 * t)
                return tuple(a + (b - a) * t for a, b in zip(m0, m1))
        return (1.0, 1.0, 1.0)

    @property
    def darkness(self) -> float:
        """0 = full day, 1 = deep night. Drives lamps and headlights."""
        avg = sum(self._multiplier()) / 3.0
        return max(0.0, min(1.0, (1.0 - avg) / 0.55))  # normalized

    @property
    def is_night(self) -> bool:
        return self.darkness > 0.35

    @property
    def headlights_on(self) -> bool:
        return self.darkness > 0.25

    # ------------------------------------------------------------------
    def tint_surface(self, width: int, height: int) -> pygame.Surface:
        """Per-pixel-alpha darkness overlay for the world."""
        mr, mg, mb = self._multiplier()
        # Compose: fill with darkness color at alpha = (1 - multiplier)
        darkness_rgba = (0, 0, 0, int(255 * (1 - (mr + mg + mb) / 3)))
        surf = pygame.Surface((width, height), pygame.SRCALPHA)
        if darkness_rgba[3] > 0:
            surf.fill(darkness_rgba)
        return surf

    def draw_lamps(self, surface: pygame.Surface,
                   pool_factory) -> None:
        """Draw lamp posts + light pools when dark (pool_factory(radius, strength))."""
        if self.darkness <= 0.05:
            return
        strength = self.darkness
        for lx, ly in LAMP_POSITIONS:
            # Post
            pygame.draw.line(surface, (70, 72, 80), (lx, ly + 18),
                             (lx, ly - 8), 3)
            pygame.draw.circle(surface, (255, 240, 190), (lx, ly - 12), 4)
            # Light pool
            pool = pool_factory(60, strength)
            surface.blit(pool, (lx - pool.get_width() // 2,
                                ly - pool.get_height() // 2))


def draw_headlights(surface: pygame.Surface,
                    position: list,
                    angle: float,
                    cone_len: float = 60.0,
                    strength: float = 1.0) -> None:
    """
    Draw a light cone from a moving vehicle at night.

    position: [x, y] world/vehicle-relative position (center)
    angle:     heading in degrees, 0 = facing right (data convention)
    cone_len: cone length in world units
    strength: light intensity multiplier
    """
    cx, cy = position[0], position[1]
    rad = math.radians(angle)
    dx, dy = math.cos(rad), math.sin(rad)   # forward unit vector
    nx, ny = -dy, dx                            # perpendicular
    tip = (cx + dx * cone_len, cy + dy * cone_len)
    base = (cx - dx * 14, cy - dy * 14)
    # Two perpendicular edges of the wedge
    p1 = (base[0] + nx * 16, base[1] + ny * 16)
    p2 = (base[0] - nx * 16, base[1] - ny * 16)
    color = (255, 250, 220)
    pygame.draw.polygon(surface, color, [p1, p2, tip])
    # Bright center line
    pygame.draw.line(surface, (255, 255, 235),
                     (base[0], base[1]), (tip[0], tip[1]), 2)
