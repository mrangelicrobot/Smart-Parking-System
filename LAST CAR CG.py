"""
Dataset generator — renders the new 8-type detailed car design into
synthetic training images for the vehicle classifier.

Each of the 8 types maps to one of the 3 parking categories:

    SPORT:  SPORT, HYBRID_SPORT_SEDAN, HYBRID_SUV_CABRIO   (all have spoilers)
    SUV:    SUV, HYBRID_SUV_SPORT, HYBRID_SUV_OPEN         (flat nose)
    SEDAN:  SEDAN, HYBRID_SEDAN_CABRIO                      (pointed nose, no spoiler)

The classifier should therefore learn: spoiler -> SPORT, flat nose -> SUV,
pointed nose without spoiler -> SEDAN.

Run:  python "LAST CAR CG.py" [images_per_type]
"""

import os
import sys
import random
import pygame

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.graphics.car import (CAR_TYPES, CATEGORY_TYPES,
                               draw_detailed_car)
from src.common.constants import SEDAN, SUV, SPORT

DATASET_DIR = "data/raw_dataset"
BG_COLOR = (45, 48, 55)
IMG_SIZE = 100

pygame.init()
screen = pygame.Surface((IMG_SIZE, IMG_SIZE))


def _clear():
    screen.fill(BG_COLOR)


def generate_dataset(images_per_class: int = 60, seed: int = 42):
    """Generate an equal number of images per parking category,
    round-robined across the category's 8-type designs."""
    random.seed(seed)
    total = 0

    for category, types in CATEGORY_TYPES.items():
        cat_dir = os.path.join(DATASET_DIR, category)
        os.makedirs(cat_dir, exist_ok=True)

        per_type = -(-images_per_class // len(types))  # ceil division
        for car_type in types:
            for i in range(per_type):
                _clear()
                color = (random.randint(40, 245),
                         random.randint(40, 245),
                         random.randint(40, 245))
                draw_detailed_car(screen, car_type,
                                  IMG_SIZE // 2, IMG_SIZE // 2,
                                  color=color, angle=0.0, scale=1.0,
                                  shadow=False)
                filename = os.path.join(
                    cat_dir, f"{category}_{car_type}_{i}.png")
                pygame.image.save(screen, filename)
                total += 1

    print(f"Generated {total} images in {DATASET_DIR} "
          f"({images_per_class} per class, ceil-split across types)")


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 20
    generate_dataset(n)
