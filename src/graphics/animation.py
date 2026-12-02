"""
Vehicle movement along a route — smooth pixel interpolation between
path cells/waypoints, with smooth rotation to face the direction of travel.
"""

import math
from typing import List, Tuple
import pygame

from src.graphics.car import draw_car
from src.graphics.layout import center_pixel
from src.graphics.parking_view import vehicle_color

DEFAULT_SPEED = 240.0
TURN_SPEED_DEG = 420.0


def _cells_to_pixels(path: List[Tuple[int, int]]) -> List[Tuple[float, float]]:
    return [(float(x), float(y)) for x, y in (center_pixel(c, r) for c, r in path)]


def _angle_between(p0: Tuple[float, float], p1: Tuple[float, float]) -> float:
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    return math.degrees(math.atan2(dy, dx))


def _shortest_angle_diff(current: float, target: float) -> float:
    return (target - current + 180.0) % 360.0 - 180.0


class MovingVehicle:
    def __init__(
        self,
        path: List[Tuple[float, float]],
        vehicle_type: str,
        vehicle_id: str,
        speed: float = DEFAULT_SPEED,
        pixel_path: bool = False,
    ):
        if not path:
            raise ValueError("Empty path")
        self.path = (
            [(float(p[0]), float(p[1])) for p in path]
            if pixel_path
            else _cells_to_pixels(path)
        )
        self.vehicle_type = vehicle_type
        self.vehicle_id = vehicle_id
        self.speed = speed

        self._seg = 0
        self._t = 0.0
        self.finished = False
        self._position = list(self.path[0])
        self._angle = self._target_segment_angle()

    def _target_segment_angle(self) -> float:
        a = self.path[self._seg]
        b = self.path[min(self._seg + 1, len(self.path) - 1)]
        if a != b:
            return _angle_between(a, b)
        return self._angle if hasattr(self, "_angle") else 0.0

    @property
    def position(self) -> Tuple[int, int]:
        return (int(self._position[0]), int(self._position[1]))

    def update(self, dt: float) -> None:
        if self.finished:
            return

        remaining = self.speed * dt

        while remaining > 0 and self._seg < len(self.path) - 1:
            a = self.path[self._seg]
            b = self.path[self._seg + 1]
            seg_len = math.hypot(b[0] - a[0], b[1] - a[1])
            if seg_len == 0:
                self._seg += 1
                continue

            # تدوير تدريجي نحو زاوية المقطع الحالي أثناء الحركة
            desired_angle = _angle_between(a, b)
            diff = _shortest_angle_diff(self._angle, desired_angle)
            max_turn = TURN_SPEED_DEG * dt
            if abs(diff) <= max_turn:
                self._angle = desired_angle
            else:
                self._angle = (
                    self._angle + math.copysign(max_turn, diff) + 180.0
                ) % 360.0 - 180.0

            needed = (1.0 - self._t) * seg_len
            if remaining >= needed:
                remaining -= needed
                self._seg += 1
                self._t = 0.0
                self._position = list(self.path[min(self._seg, len(self.path) - 1)])
            else:
                self._t += remaining / seg_len
                remaining = 0.0
                ax, ay = a
                bx, by = b
                self._position = [ax + (bx - ax) * self._t, ay + (by - ay) * self._t]

        if self._seg >= len(self.path) - 1:
            self._position = list(self.path[-1])
            self._angle = _angle_between(self.path[-2], self.path[-1]) if len(self.path) >= 2 else self._angle
            self.finished = True

    def draw(self, surface: pygame.Surface) -> None:
        color = vehicle_color(self.vehicle_id)
        draw_car(
            surface,
            self.vehicle_type,
            int(self._position[0]),
            int(self._position[1]),
            color=color,
            angle=self._angle,
            scale=0.95,
        )