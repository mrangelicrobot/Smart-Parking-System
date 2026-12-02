"""
Vehicle movement along a route — smooth pixel interpolation between
path cells, with rotation to face the direction of travel.

The path comes from AI's find_path(). This module animates only;
it never computes routes or changes parking state itself.
"""

import math
import pygame
from typing import List, Optional, Tuple

from src.graphics.layout import CELL_SIZE, center_pixel
from src.graphics.car import draw_car
from src.graphics.parking_view import vehicle_color

# Speed in pixels per second
DEFAULT_SPEED = 220.0


def _cells_to_pixels(path: List[Tuple[int, int]]) -> List[Tuple[int, int]]:
    """Convert grid cells to center pixel coordinates."""
    return [center_pixel(c, r) for c, r in path]


def _angle_between(p0: Tuple[int, int], p1: Tuple[int, int]) -> float:
    """Heading in degrees for movement from p0 to p1 (Pygame y-down)."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    return math.degrees(math.atan2(dy, dx))


class MovingVehicle:
    """
    A vehicle being animated along a path.

    Usage:
        mv = MovingVehicle(path, vehicle_type, vehicle_id)
        # each frame:
        mv.update(dt)          # advance by dt seconds
        mv.draw(screen)        # draw at current position
        if mv.finished: ...
    """

    def __init__(self, path: List[Tuple[int, int]], vehicle_type: str,
                 vehicle_id: str, speed: float = DEFAULT_SPEED):
        if not path:
            raise ValueError("Empty path")
        self.path = _cells_to_pixels(path)
        self.vehicle_type = vehicle_type
        self.vehicle_id = vehicle_id
        self.speed = speed

        self._seg = 0                     # current segment index
        self._t = 0.0                     # progress within segment [0,1]
        self.finished = False
        self._position = list(self.path[0])
        self._angle = 0.0
        self._update_angle()

    # ------------------------------------------------------------------
    @property
    def position(self) -> Tuple[int, int]:
        return (int(self._position[0]), int(self._position[1]))

    def _update_angle(self) -> None:
        a = self.path[self._seg]
        b = self.path[min(self._seg + 1, len(self.path) - 1)]
        if a != b:
            self._angle = _angle_between(a, b)

    # ------------------------------------------------------------------
    def update(self, dt: float) -> None:
        """Advance the animation by dt seconds."""
        if self.finished:
            return
        remaining = self.speed * dt

        while remaining > 0 and self._seg < len(self.path) - 1:
            a = self.path[self._seg]
            b = self.path[self._seg + 1]
            seg_len = math.hypot(b[0] - a[0], b[1] - a[1])
            if seg_len == 0:
                self._seg += 1
                self._update_angle()
                continue
            needed = (1.0 - self._t) * seg_len
            if remaining >= needed:
                remaining -= needed
                self._seg += 1
                self._t = 0.0
                self._update_angle()
            else:
                self._t += remaining / seg_len
                remaining = 0

            # interpolate
            ax, ay = a
            bx, by = b
            self._position = [ax + (bx - ax) * self._t,
                              ay + (by - ay) * self._t]

        if self._seg >= len(self.path) - 1:
            self._position = list(self.path[-1])
            self.finished = True

    # ------------------------------------------------------------------
    def draw(self, surface: pygame.Surface, light_level: float = 1.0) -> None:
        color = vehicle_color(self.vehicle_id)
        # Car sprites face "right" (nose along +x) at angle 0 — matching
        # the dataset rendering — so the rotation angle maps directly.
        draw_car(surface, self.vehicle_type,
                 int(self._position[0]), int(self._position[1]),
                 color=color, angle=self._angle, scale=0.8)

        # Draw headlights at night (light_level < 0.5)
        if light_level < 0.5:
            from src.graphics.lighting import draw_headlights
            draw_headlights(surface, self._position, self._angle)
