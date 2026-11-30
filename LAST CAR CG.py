import pygame
import random
import math
import os

# Create directory for dataset if it doesn't exist
DATASET_DIR = "data/raw_dataset"
os.makedirs(DATASET_DIR, exist_ok=True)

# تهيئة Pygame (hidden screen)
pygame.init()
WIDTH, HEIGHT = 100, 100 # Smaller size for car images
screen = pygame.Surface((WIDTH, HEIGHT))

class Car:
    def __init__(self, car_type=None):
        self.x = WIDTH // 2
        self.y = HEIGHT // 2

        # Mapping all types to the 3 target categories
        type_mapping = {
            "SPORT": "SPORT",
            "SUV": "SUV",
            "SEDAN": "SEDAN",
            "HYBRID_SPORT_SEDAN": "SPORT", # Arbitrary classification for hybrids
            "HYBRID_SUV_SEDAN": "SUV",
            "HYBRID_SUV_SPORT": "SPORT"
        }

        types = list(type_mapping.keys())
        self.car_type = car_type if car_type else random.choice(types)
        self.category = type_mapping[self.car_type]

        # 🎨 تنوع كامل في الألوان
        self.color = (random.randint(40, 245), random.randint(40, 245), random.randint(40, 245))

        # تخصيص الخصائص الشكلية البحتة حسب النوع
        if self.car_type in ["SPORT", "HYBRID_SPORT_SEDAN", "HYBRID_SUV_SPORT"]:
            self.has_spoiler = True
        else:
            self.has_spoiler = False

        if self.car_type == "SPORT":
            self.open_roof = True
        else:
            self.open_roof = False

        if self.car_type in ["SPORT", "SEDAN", "HYBRID_SPORT_SEDAN"]:
            self.pointed_nose = True
        else:
            self.pointed_nose = False

    def draw(self, surface):
        surface.fill((45, 48, 55)) # Background
        # رسم جسم السيارة هندسياً
        if self.pointed_nose:
            body_pts = [
                (self.x - 25, self.y - 12),
                (self.x + 20, self.y - 12),
                (self.x + 32, self.y),
                (self.x + 20, self.y + 12),
                (self.x - 25, self.y + 12)
            ]
        else:
            body_pts = [
                (self.x - 25, self.y - 14),
                (self.x + 25, self.y - 14),
                (self.x + 25, self.y + 14),
                (self.x - 25, self.y + 14)
            ]

        pygame.draw.polygon(surface, self.color, body_pts)
        pygame.draw.polygon(surface, (20, 20, 20), body_pts, 2)

        if not self.open_roof:
            roof_rect = pygame.Rect(self.x - 10, self.y - 9, 24, 18)
            pygame.draw.rect(surface, (210, 230, 255), roof_rect)
            pygame.draw.rect(surface, (40, 40, 40), roof_rect, 1)
        else:
            roof_rect = pygame.Rect(self.x - 6, self.y - 8, 16, 16)
            pygame.draw.rect(surface, (30, 30, 30), roof_rect)

        if self.has_spoiler:
            spoiler_rect = pygame.Rect(self.x - 28, self.y - 16, 6, 32)
            pygame.draw.rect(surface, (10, 10, 10), spoiler_rect)

        wheel_color = (15, 15, 15)
        pygame.draw.rect(surface, wheel_color, (self.x - 18, self.y - 17, 8, 5))
        pygame.draw.rect(surface, wheel_color, (self.x + 10, self.y - 17, 8, 5))
        pygame.draw.rect(surface, wheel_color, (self.x - 18, self.y + 12, 8, 5))
        pygame.draw.rect(surface, wheel_color, (self.x + 10, self.y + 12, 8, 5))

def generate_dataset(num_images_per_class=50):
    categories = ["SEDAN", "SUV", "SPORT"]
    for category in categories:
        cat_dir = os.path.join(DATASET_DIR, category)
        os.makedirs(cat_dir, exist_ok=True)

        # We need to map back to a type to generate it
        for i in range(num_images_per_class):
            # Select a type that maps to this category
            # This is a bit simplistic, but should work for generation
            if category == "SEDAN":
                car = Car("SEDAN")
            elif category == "SUV":
                car = Car("SUV")
            else:
                car = Car("SPORT")

            car.draw(screen)
            filename = os.path.join(cat_dir, f"{category}_{i}.png")
            pygame.image.save(screen, filename)
    print(f"Dataset generated in {DATASET_DIR}")

if __name__ == "__main__":
    generate_dataset()
