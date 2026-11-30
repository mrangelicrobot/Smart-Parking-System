"""
Car drawing module — geometric Pygame renderers for SEDAN, SUV, SPORT.

Each car is drawn relative to a center (cx, cy) point.
Implements 2D translation and rotation transformations as required
by the Computer Graphics syllabus.
"""

import math
import pygame
from typing import Tuple

from src.common.constants import SEDAN, SUV, SPORT


def _rotate_points(points, angle_deg: float,
                   cx: float, cy: float):
    """
    Rotate a list of (x, y) points around (cx, cy) by angle_deg degrees.
    Returns a list of (int, int) tuples.
    """
    angle = math.radians(angle_deg)
    cos_a, sin_a = math.cos(angle), math.sin(angle)
    rotated = []
    for px, py in points:
        dx, dy = px - cx, py - cy
        rx = cx + dx * cos_a - dy * sin_a
        ry = cy + dx * sin_a + dy * cos_a
        rotated.append((int(rx), int(ry)))
    return rotated


def _translate(points, dx: float, dy: float):
    return [(int(px + dx), int(py + dy)) for px, py in points]


def draw_sedan(surface: pygame.Surface,
               cx: int, cy: int,
               color: Tuple[int, int, int] = (60, 120, 220),
               angle: float = 0.0,
               scale: float = 1.0) -> None:
    """
    Draw a geometric Sedan at (cx, cy).
    Shape: elongated body with pointed nose, closed roof.
    """
    w, h = int(28 * scale), int(12 * scale)
    rw, rh = int(14 * scale), int(8 * scale)

    body = [
        (-w,  -h // 2),
        ( w,  -h // 2),
        ( w + h // 2, 0),
        ( w,   h // 2),
        (-w,   h // 2),
    ]
    roof = [
        (-rw // 2, -h // 2 - rh),
        ( rw // 2, -h // 2 - rh),
        ( rw // 2, -h // 2),
        (-rw // 2, -h // 2),
    ]

    if angle != 0.0:
        body = _rotate_points(body, angle, 0, 0)
        roof = _rotate_points(roof, angle, 0, 0)

    body = _translate(body, cx, cy)
    roof = _translate(roof, cx, cy)

    pygame.draw.polygon(surface, color, body)
    pygame.draw.polygon(surface, (20, 20, 20), body, 2)
    pygame.draw.polygon(surface, (210, 230, 255), roof)
    pygame.draw.polygon(surface, (40, 40, 40), roof, 1)

    _draw_wheels(surface, cx, cy, w, h, angle, scale)


def draw_suv(surface: pygame.Surface,
             cx: int, cy: int,
             color: Tuple[int, int, int] = (60, 180, 80),
             angle: float = 0.0,
             scale: float = 1.0) -> None:
    """
    Draw a geometric SUV at (cx, cy).
    Shape: flat nose, boxy tall body.
    """
    w, h = int(28 * scale), int(16 * scale)
    rw, rh = int(20 * scale), int(10 * scale)

    body = [
        (-w, -h // 2),
        ( w, -h // 2),
        ( w,  h // 2),
        (-w,  h // 2),
    ]
    roof = [
        (-rw // 2, -h // 2 - rh),
        ( rw // 2, -h // 2 - rh),
        ( rw // 2, -h // 2),
        (-rw // 2, -h // 2),
    ]

    if angle != 0.0:
        body = _rotate_points(body, angle, 0, 0)
        roof = _rotate_points(roof, angle, 0, 0)

    body = _translate(body, cx, cy)
    roof = _translate(roof, cx, cy)

    pygame.draw.polygon(surface, color, body)
    pygame.draw.polygon(surface, (20, 20, 20), body, 2)
    pygame.draw.polygon(surface, (210, 230, 255), roof)
    pygame.draw.polygon(surface, (40, 40, 40), roof, 1)

    _draw_wheels(surface, cx, cy, w, h, angle, scale)


def draw_sport(surface: pygame.Surface,
               cx: int, cy: int,
               color: Tuple[int, int, int] = (220, 70, 70),
               angle: float = 0.0,
               scale: float = 1.0) -> None:
    """
    Draw a geometric Sport car at (cx, cy).
    Shape: pointed nose, open roof (dark interior), rear spoiler.
    """
    w, h = int(30 * scale), int(10 * scale)
    rw, rh = int(12 * scale), int(7 * scale)
    sp_w, sp_h = int(4 * scale), int(h + 4)

    body = [
        (-w,  -h // 2),
        ( w,  -h // 2),
        ( w + h, 0),
        ( w,   h // 2),
        (-w,   h // 2),
    ]
    # Open roof = dark rectangle
    roof = [
        (-rw // 2, -h // 2 - rh),
        ( rw // 2, -h // 2 - rh),
        ( rw // 2, -h // 2),
        (-rw // 2, -h // 2),
    ]
    # Spoiler at rear
    spoiler = [
        (-w - sp_w, -h // 2 - 2),
        (-w,        -h // 2 - 2),
        (-w,         h // 2 + 2),
        (-w - sp_w,  h // 2 + 2),
    ]

    if angle != 0.0:
        body = _rotate_points(body, angle, 0, 0)
        roof = _rotate_points(roof, angle, 0, 0)
        spoiler = _rotate_points(spoiler, angle, 0, 0)

    body    = _translate(body,    cx, cy)
    roof    = _translate(roof,    cx, cy)
    spoiler = _translate(spoiler, cx, cy)

    pygame.draw.polygon(surface, color, body)
    pygame.draw.polygon(surface, (20, 20, 20), body, 2)
    pygame.draw.polygon(surface, (30, 30, 30), roof)   # open/dark
    pygame.draw.polygon(surface, (10, 10, 10), spoiler)

    _draw_wheels(surface, cx, cy, w, h, angle, scale)


def draw_car(surface: pygame.Surface,
             vehicle_type: str,
             cx: int, cy: int,
             color: Tuple[int, int, int] = None,
             angle: float = 0.0,
             scale: float = 1.0) -> None:
    """Dispatch to the correct car renderer."""
    defaults = {SEDAN: (60, 120, 220), SUV: (60, 180, 80), SPORT: (220, 70, 70)}
    c = color if color is not None else defaults.get(vehicle_type, (200, 200, 200))
    if vehicle_type == SEDAN:
        draw_sedan(surface, cx, cy, c, angle, scale)
    elif vehicle_type == SUV:
        draw_suv(surface, cx, cy, c, angle, scale)
    elif vehicle_type == SPORT:
        draw_sport(surface, cx, cy, c, angle, scale)


def _draw_wheels(surface, cx, cy, w, h, angle, scale):
    """Draw four wheels (small dark rectangles) around the car body."""
    ww, wh = int(6 * scale), int(4 * scale)
    offsets = [
        (-w // 2,  -h // 2 - wh // 2),
        ( w // 2,  -h // 2 - wh // 2),
        (-w // 2,   h // 2 - wh // 2),
        ( w // 2,   h // 2 - wh // 2),
    ]
    if angle != 0.0:
        offsets = _rotate_points(offsets, angle, 0, 0)
    for ox, oy in offsets:
        rect = pygame.Rect(cx + ox - ww // 2, cy + oy, ww, wh)
        pygame.draw.rect(surface, (20, 20, 20), rect)
