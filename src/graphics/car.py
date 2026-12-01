"""
Car drawing module — detailed geometric Pygame renderers.

Ported from the "8 unique car & hybrid types generator" design. Every car
is defined by three binary traits:

    has_spoiler   — rear wing (black vertical bar at the rear)
    open_roof     — convertible (dark cockpit) vs closed (light roof)
    pointed_nose  — tapered front (sedan/sport) vs flat front (SUV)

The 8 types are all trait permutations. They map onto the 3 parking
categories as follows (this is the rule the classifier should learn):

    spoiler present                      -> SPORT
    no spoiler + flat nose               -> SUV
    no spoiler + pointed nose            -> SEDAN

All drawing is done relative to a center (cx, cy) with scale and
rotation, implementing the 2D translation/rotation transformations
required by the Computer Graphics syllabus.
"""

import math
import random
import pygame
from typing import List, Optional, Tuple

from src.common.constants import SEDAN, SUV, SPORT

# ---------------------------------------------------------------------------
# The 8 car types: name -> (has_spoiler, open_roof, pointed_nose)
# ---------------------------------------------------------------------------
CAR_TYPES = {
    "SPORT":               (True,  True,  True),
    "SUV":                 (False, False, False),
    "SEDAN":               (False, False, True),
    "HYBRID_SPORT_SEDAN":  (True,  False, True),
    "HYBRID_SUV_SPORT":    (True,  False, False),
    "HYBRID_SEDAN_CABRIO": (False, True,  True),
    "HYBRID_SUV_CABRIO":   (True,  True,  False),
    "HYBRID_SUV_OPEN":     (False, True,  False),
}

# Which of the 8 types belong to each parking category.
# SPORT = every spoiler type; SUV = flat nose, no spoiler;
# SEDAN = pointed nose, no spoiler. This keeps the traits the
# classifier uses (spoiler / nose) perfectly aligned with the labels.
CATEGORY_TYPES = {
    SPORT: ["SPORT", "HYBRID_SPORT_SEDAN", "HYBRID_SUV_SPORT",
            "HYBRID_SUV_CABRIO"],
    SUV:   ["SUV", "HYBRID_SUV_OPEN"],
    SEDAN: ["SEDAN", "HYBRID_SEDAN_CABRIO"],
}

# Every type back to its parking category
TYPE_CATEGORY = {
    t: cat for cat, types in CATEGORY_TYPES.items() for t in types
}


# ---------------------------------------------------------------------------
# 2D transforms
# ---------------------------------------------------------------------------
def _xf(points: List[Tuple[float, float]],
        cx: float, cy: float,
        angle: float = 0.0, scale: float = 1.0):
    """Scale, rotate (around origin) and translate a list of (x, y) points."""
    a = math.radians(angle)
    cos_a, sin_a = math.cos(a), math.sin(a)
    out = []
    for px, py in points:
        px, py = px * scale, py * scale
        rx = px * cos_a - py * sin_a
        ry = px * sin_a + py * cos_a
        out.append((int(round(cx + rx)), int(round(cy + ry))))
    return out


def _rect_poly(x, y, w, h):
    """Corners of a rect given in (x, y, w, h) relative to the car center."""
    return [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]


# ---------------------------------------------------------------------------
# The detailed car renderer (all 8 types)
# ---------------------------------------------------------------------------
def draw_detailed_car(surface: pygame.Surface,
                      car_type: str,
                      cx: int, cy: int,
                      color: Optional[Tuple[int, int, int]] = None,
                      angle: float = 0.0,
                      scale: float = 1.0,
                      shadow: bool = True) -> None:
    """
    Draw one of the 8 car types at (cx, cy).

    Args:
        car_type: key of CAR_TYPES (e.g. "HYBRID_SPORT_SEDAN")
        cx, cy:   center of the car in surface coordinates
        color:    body paint; random if None
        angle:    rotation in degrees (0 = facing right)
        scale:    size multiplier (1.0 spans about 66x36 px)
        shadow:   draw the drop shadow (disable on dataset images so the
                  shape-feature mask sees only the car)
    """
    if car_type not in CAR_TYPES:
        car_type = "SEDAN"
    has_spoiler, open_roof, pointed_nose = CAR_TYPES[car_type]

    if color is None:
        color = (random.randint(40, 245),
                 random.randint(40, 245),
                 random.randint(40, 245))
    r, g, b = color
    dark_shade = (max(0, int(r * 0.72)), max(0, int(g * 0.72)), max(0, int(b * 0.72)))
    light_shade = (min(255, int(r * 1.18)), min(255, int(g * 1.18)), min(255, int(b * 1.18)))
    glass_color = (32, 38, 46)
    glass_glint = (75, 90, 105)
    outline = (20, 22, 26)
    lw = max(1, int(round(scale)))

    def xf(pts):
        return _xf(pts, cx, cy, angle, scale)

    def xline(p1, p2):
        (x1, y1), (x2, y2) = xf([p1, p2])
        pygame.draw.line(surface, dark_shade, (x1, y1), (x2, y2), lw)

    # Drop shadow -----------------------------------------------------------
    if shadow:
        pygame.draw.polygon(surface, (28, 30, 35),
                            xf(_rect_poly(-32, -16, 66, 36)))

    # Wheels ----------------------------------------------------------------
    wheel_color = (15, 15, 18)
    for wx in (-19, 11):
        for wy in (-17, 13):
            pygame.draw.polygon(surface, wheel_color,
                                xf(_rect_poly(wx, wy, 10, 4)))

    # Body ------------------------------------------------------------------
    if pointed_nose:
        body_pts = [(-30, -11), (-24, -14), (14, -14), (28, -10),
                    (33, -5), (33, 5), (28, 10), (14, 14),
                    (-24, 14), (-30, 11)]
    else:
        body_pts = [(-31, -13), (-26, -15), (25, -15), (31, -11),
                    (31, 11), (25, 15), (-26, 15), (-31, 13)]
    body = xf(body_pts)
    pygame.draw.polygon(surface, color, body)

    # Hood ------------------------------------------------------------------
    if pointed_nose:
        hood_pts = [(10, -9), (27, -6), (27, 6), (10, 9)]
        pygame.draw.polygon(surface, light_shade, xf(hood_pts))
        xline((12, -5), (26, -3))
        xline((12, 5), (26, 3))
    else:
        pygame.draw.polygon(surface, light_shade, xf(_rect_poly(12, -10, 15, 20)))
        xline((14, -6), (25, -6))
        xline((14, 6), (25, 6))

    pygame.draw.polygon(surface, outline, body, 2 * lw if scale > 0.6 else 1)

    # Side mirrors ------------------------------------------------------------
    for sy, ey in ((-14, -18), (14, 18)):
        mirror = [(7, sy), (11, ey), (13, sy)]
        pygame.draw.polygon(surface, color, xf(mirror))
        pygame.draw.polygon(surface, outline, xf(mirror), 1)

    # Glass -------------------------------------------------------------------
    if pointed_nose:
        front_glass = [(2, -10), (12, -8), (12, 8), (2, 10)]
        rear_glass = [(-22, -8), (-14, -10), (-14, 10), (-22, 8)]
    else:
        front_glass = [(5, -11), (13, -10), (13, 10), (5, 11)]
        rear_glass = [(-25, -10), (-19, -11), (-19, 11), (-25, 10)]

    fg = xf(front_glass)
    pygame.draw.polygon(surface, glass_color, fg)
    (gx1, gy1), (gx2, gy2) = xf([(4, -8), (11, -6)])
    pygame.draw.line(surface, glass_glint, (gx1, gy1), (gx2, gy2), lw)
    pygame.draw.polygon(surface, (18, 20, 24), fg, 1)

    rg = xf(rear_glass)
    pygame.draw.polygon(surface, glass_color, rg)
    pygame.draw.polygon(surface, (18, 20, 24), rg, 1)

    for sy in (-12, 12):
        strip = [(-12, sy), (1, sy), (-1, sy - sy // 6), (-11, sy - sy // 6)]
        pygame.draw.polygon(surface, glass_color, xf(strip))

    # Roof (closed) or cockpit (open) ------------------------------------------
    if not open_roof:
        if pointed_nose:
            roof = _rect_poly(-14, -9, 16, 18)
        else:
            roof = _rect_poly(-19, -10, 24, 20)
        rp = xf(roof)
        pygame.draw.polygon(surface, light_shade, rp)
        pygame.draw.polygon(surface, dark_shade, rp, 1)
        if not pointed_nose:
            xline((-15, -8), (2, -8))
            xline((-15, 8), (2, 8))
    else:
        cockpit = _rect_poly(-13, -9, 15, 18)
        cp = xf(cockpit)
        pygame.draw.polygon(surface, (42, 34, 30), cp)
        pygame.draw.polygon(surface, (20, 20, 22), cp, 1)
        seat_w = max(2, int(round(6 * scale)))
        if seat_w >= 4:
            for sy in (-7, 2):
                pygame.draw.polygon(surface, (75, 62, 55),
                                   xf(_rect_poly(-10, sy, 6, 5)))
        steering = xf([(-1, -4)])[0]
        pygame.draw.circle(surface, (25, 25, 28), steering,
                           max(1, int(round(2 * scale))))

    # Rear spoiler --------------------------------------------------------------
    if has_spoiler:
        sp = xf(_rect_poly(-33, -16, 6, 32))
        pygame.draw.polygon(surface, (10, 10, 12), sp)
        pygame.draw.polygon(surface, (25, 25, 30), sp, 1)

    # Lights ---------------------------------------------------------------------
    head_y = -8.5 if pointed_nose else -8.5
    for hy in (head_y, 8.5):
        hc = xf([(29, hy)])[0]
        rad = max(2, int(round(2.5 * scale)))
        pygame.draw.circle(surface, (255, 248, 210), hc, rad)

    for ly in (-11, 6):
        pygame.draw.polygon(surface, (215, 35, 35),
                            xf(_rect_poly(-31, ly, 2, 5)))


# ---------------------------------------------------------------------------
# Backwards-compatible dispatch used by the parking app
# ---------------------------------------------------------------------------
DEFAULT_COLORS = {SEDAN: (60, 120, 220), SUV: (60, 180, 80), SPORT: (220, 70, 70)}


def draw_car(surface: pygame.Surface,
             vehicle_type: str,
             cx: int, cy: int,
             color: Optional[Tuple[int, int, int]] = None,
             angle: float = 0.0,
             scale: float = 1.0,
             variant: int = 0) -> None:
    """
    Draw a car for one of the 3 parking categories.

    `variant` selects which of the category's 8-type designs is used, so
    parked cars of the same category still look different. 0 = the pure
    type; pass e.g. a vehicle id to get a stable per-vehicle choice.
    """
    types = CATEGORY_TYPES.get(vehicle_type, CATEGORY_TYPES[SEDAN])
    car_type = types[variant % len(types)]
    c = color if color is not None else DEFAULT_COLORS.get(vehicle_type, (200, 200, 200))
    draw_detailed_car(surface, car_type, cx, cy, c, angle, scale)
