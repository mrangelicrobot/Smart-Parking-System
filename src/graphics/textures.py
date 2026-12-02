"""
Procedural texture surfaces (G2) — asphalt noise and grass fill.

Generated once at startup with a fixed seed so the look is stable
across runs. Kept separate from parking_view so tests can build
each surface in isolation.
"""

import random
from typing import Optional, Tuple

import pygame


def asphalt_surface(width: int, height: int,
                    base: Tuple[int, int, int] = (45, 48, 55),
                    seed: int = 0) -> pygame.Surface:
    """
    Dark asphalt with speckled noise: base color plus random lighter
    and darker grains, and faint horizontal wear lines.
    """
    rng = random.Random(seed)
    surf = pygame.Surface((width, height))
    surf.fill(base)
    n_grains = (width * height) // 40
    for _ in range(n_grains):
        x = rng.randrange(width)
        y = rng.randrange(height)
        if rng.random() < 0.5:
            c = (base[0] + rng.randint(2, 8),
                 base[1] + rng.randint(2, 8),
                 base[2] + rng.randint(2, 8))
        else:
            c = (max(0, base[0] - rng.randint(2, 6)),
                 max(0, base[1] - rng.randint(2, 6)),
                 max(0, base[2] - rng.randint(2, 6)))
        surf.set_at((x, y), c)
    # Wear lines (very faint)
    for _ in range(max(1, height // 200)):
        y = rng.randrange(height)
        for x in range(0, width, 4):
            surf.set_at((x, y), (base[0] + 3, base[1] + 3, base[2] + 3))
    return surf


def grass_surface(width: int, height: int,
                  base: Tuple[int, int, int] = (34, 46, 30),
                  seed: int = 0) -> pygame.Surface:
    """
    Grass fill for the non-road, non-slot world background: base
    green with speckled blades in slightly varied greens.
    """
    rng = random.Random(seed)
    surf = pygame.Surface((width, height))
    surf.fill(base)
    n_blades = (width * height) // 30
    for _ in range(n_blades):
        x = rng.randrange(width)
        y = rng.randrange(height)
        g = base[1] + rng.randint(-8, 14)
        surf.set_at((x, y), (base[0] + rng.randint(-4, 6),
                             max(0, min(255, g)),
                             base[2] + rng.randint(-4, 6)))
    return surf


def lamp_pool_surface(radius: int,
                      strength: float = 1.0) -> pygame.Surface:
    """
    Radial light pool for a street lamp (G5): a per-pixel alpha
    surface, transparent at the rim, warm white at the center.
    """
    r = max(1, radius)
    surf = pygame.Surface((2 * r, 2 * r), pygame.SRCALPHA)
    cx = cy = r
    max_d2 = r * r
    for x in range(2 * r):
        for y in range(2 * r):
            d2 = (x - cx) ** 2 + (y - cy) ** 2
            if d2 >= max_d2:
                continue
            # falloff: 1 at center -> 0 at rim (squared distance, eased)
            t = 1.0 - (d2 / max_d2)
            alpha = int(90 * (t ** 1.5) * strength)
            surf.set_at((x, y), (255, 240, 190, alpha))
    return surf
