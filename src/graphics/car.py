import random
import pygame


class Car:
    _label_font = None

    def __init__(self, x, y, car_type=None, color=None, angle=0, scale=1.0):
        self.x = x
        self.y = y
        self.angle = angle
        self.scale = scale

        # الـ 8 أصناف الكاملة (الأنواع الأساسية والهجائن بجميع التباديل)
        types = [
            "SPORT",               # 1. (Spoiler=T, Roof=T, Nose=T)
            "SUV",                 # 2. (Spoiler=F, Roof=F, Nose=F)
            "SEDAN",               # 3. (Spoiler=F, Roof=F, Nose=T)
            "HYBRID_SPORT_SEDAN",  # 4. (Spoiler=T, Roof=F, Nose=T)
            "HYBRID_SUV_SPORT",    # 5. (Spoiler=T, Roof=F, Nose=F)
            "HYBRID_SEDAN_CABRIO", # 6. (Spoiler=F, Roof=T, Nose=T)
            "HYBRID_SUV_CABRIO",   # 7. (Spoiler=T, Roof=T, Nose=F)
            "HYBRID_SUV_OPEN",     # 8. (Spoiler=F, Roof=T, Nose=F)
        ]

        self.car_type = str(car_type).upper() if car_type else random.choice(types)

        if color:
            self.color = color
        else:
            self.color = (
                random.randint(40, 245),
                random.randint(40, 245),
                random.randint(40, 245),
            )

        # تعيين الخصائص بدقة لكل صنف من الـ 8 أصناف لتتوافق مع استخراج الميزات
        if self.car_type == "SPORT":
            self.has_spoiler = True
            self.open_roof = True
            self.pointed_nose = True

        elif self.car_type == "SUV":
            self.has_spoiler = False
            self.open_roof = False
            self.pointed_nose = False

        elif self.car_type == "SEDAN":
            self.has_spoiler = False
            self.open_roof = False
            self.pointed_nose = True

        elif self.car_type == "HYBRID_SPORT_SEDAN":
            self.has_spoiler = True
            self.open_roof = False
            self.pointed_nose = True

        elif self.car_type == "HYBRID_SUV_SPORT":
            self.has_spoiler = True
            self.open_roof = False
            self.pointed_nose = False

        elif self.car_type == "HYBRID_SEDAN_CABRIO":
            self.has_spoiler = False
            self.open_roof = True
            self.pointed_nose = True

        elif self.car_type == "HYBRID_SUV_CABRIO":
            self.has_spoiler = True
            self.open_roof = True
            self.pointed_nose = False

        elif self.car_type == "HYBRID_SUV_OPEN":
            self.has_spoiler = False
            self.open_roof = True
            self.pointed_nose = False

        else:
            self.has_spoiler = False
            self.open_roof = False
            self.pointed_nose = True

    def update_position(self, x, y, angle=0):
        """تحديث إحداثيات وزاوية السيارة."""
        self.x = x
        self.y = y
        self.angle = angle

    def _short_label(self) -> str:
        """اختصار واضح ومقروء لاسم الفئة ليظهر فوق السيارة."""
        labels_map = {
            "SPORT": "SPORT",
            "SUV": "SUV",
            "SEDAN": "SEDAN",
            "HYBRID_SPORT_SEDAN": "HYB-SPT-SED",
            "HYBRID_SUV_SPORT": "HYB-SUV-SPT",
            "HYBRID_SEDAN_CABRIO": "SEDAN-CAB",
            "HYBRID_SUV_CABRIO": "SUV-CAB",
            "HYBRID_SUV_OPEN": "SUV-OPEN",
        }
        return labels_map.get(self.car_type, self.car_type)

    @classmethod
    def _get_label_font(cls):
        if not pygame.font.get_init():
            pygame.font.init()
        if cls._label_font is None:
            cls._label_font = pygame.font.SysFont("arial", 14, bold=True)
        return cls._label_font

    def _render_base_surface(self) -> pygame.Surface:
        """رسم تفصيلي للسيارة على سطح شفاف لتسهيل التدوير والتحجيم."""
        w, h = 76, 44
        cx, cy = w // 2, h // 2
        surf = pygame.Surface((w, h), pygame.SRCALPHA)

        r, g, b = self.color
        dark_shade = (max(0, int(r * 0.72)), max(0, int(g * 0.72)), max(0, int(b * 0.72)))
        light_shade = (min(255, int(r * 1.18)), min(255, int(g * 1.18)), min(255, int(b * 1.18)))
        glass_color = (32, 38, 46)
        glass_glint = (75, 90, 105)

        # ظل السيارة
        shadow_rect = pygame.Rect(cx - 32, cy - 16, 66, 36)
        pygame.draw.rect(surf, (28, 30, 35, 160), shadow_rect, border_radius=12)

        # العجلات
        wheel_color = (15, 15, 18)
        for wx in (-19, 11):
            for wy in (-17, 13):
                pygame.draw.rect(surf, wheel_color, (cx + wx, cy + wy, 10, 4), border_radius=2)

        # هيكل السيارة (مدبب أو مربع)
        if self.pointed_nose:
            body_pts = [
                (cx - 30, cy - 11),
                (cx - 24, cy - 14),
                (cx + 14, cy - 14),
                (cx + 28, cy - 10),
                (cx + 33, cy - 5),
                (cx + 33, cy + 5),
                (cx + 28, cy + 10),
                (cx + 14, cy + 14),
                (cx - 24, cy + 14),
                (cx - 30, cy + 11),
            ]
        else:
            body_pts = [
                (cx - 31, cy - 13),
                (cx - 26, cy - 15),
                (cx + 25, cy - 15),
                (cx + 31, cy - 11),
                (cx + 31, cy + 11),
                (cx + 25, cy + 15),
                (cx - 26, cy + 15),
                (cx - 31, cy + 13),
            ]

        pygame.draw.polygon(surf, self.color, body_pts)

        # غطاء المحرك (Hood)
        if self.pointed_nose:
            hood_pts = [
                (cx + 10, cy - 9),
                (cx + 27, cy - 6),
                (cx + 27, cy + 6),
                (cx + 10, cy + 9),
            ]
            pygame.draw.polygon(surf, light_shade, hood_pts)
            pygame.draw.line(surf, dark_shade, (cx + 12, cy - 5), (cx + 26, cy - 3), 1)
            pygame.draw.line(surf, dark_shade, (cx + 12, cy + 5), (cx + 26, cy + 3), 1)
        else:
            hood_rect = pygame.Rect(cx + 12, cy - 10, 15, 20)
            pygame.draw.rect(surf, light_shade, hood_rect, border_radius=3)
            pygame.draw.line(surf, dark_shade, (cx + 14, cy - 6), (cx + 25, cy - 6), 1)
            pygame.draw.line(surf, dark_shade, (cx + 14, cy + 6), (cx + 25, cy + 6), 1)

        pygame.draw.polygon(surf, (20, 22, 26), body_pts, 2)

        # المرايا الجانبية
        pygame.draw.polygon(surf, self.color, [(cx + 7, cy - 14), (cx + 11, cy - 18), (cx + 13, cy - 14)])
        pygame.draw.polygon(surf, (20, 22, 26), [(cx + 7, cy - 14), (cx + 11, cy - 18), (cx + 13, cy - 14)], 1)
        pygame.draw.polygon(surf, self.color, [(cx + 7, cy + 14), (cx + 11, cy + 18), (cx + 13, cy + 14)])
        pygame.draw.polygon(surf, (20, 22, 26), [(cx + 7, cy + 14), (cx + 11, cy + 18), (cx + 13, cy + 14)], 1)

        # الزجاج الأمامي والخلفي
        if self.pointed_nose:
            front_glass = [
                (cx + 2, cy - 10),
                (cx + 12, cy - 8),
                (cx + 12, cy + 8),
                (cx + 2, cy + 10),
            ]
            rear_glass = [
                (cx - 22, cy - 8),
                (cx - 14, cy - 10),
                (cx - 14, cy + 10),
                (cx - 22, cy + 8),
            ]
        else:
            front_glass = [
                (cx + 5, cy - 11),
                (cx + 13, cy - 10),
                (cx + 13, cy + 10),
                (cx + 5, cy + 11),
            ]
            rear_glass = [
                (cx - 25, cy - 10),
                (cx - 19, cy - 11),
                (cx - 19, cy + 11),
                (cx - 25, cy + 10),
            ]

        pygame.draw.polygon(surf, glass_color, front_glass)
        pygame.draw.line(
            surf,
            glass_glint,
            (front_glass[0][0] + 2, front_glass[0][1] + 2),
            (front_glass[1][0] - 1, front_glass[1][1] + 3),
            2,
        )
        pygame.draw.polygon(surf, (18, 20, 24), front_glass, 1)

        pygame.draw.polygon(surf, glass_color, rear_glass)
        pygame.draw.polygon(surf, (18, 20, 24), rear_glass, 1)

        pygame.draw.polygon(surf, glass_color, [(cx - 12, cy - 12), (cx + 1, cy - 12), (cx - 1, cy - 10), (cx - 11, cy - 10)])
        pygame.draw.polygon(surf, glass_color, [(cx - 12, cy + 12), (cx + 1, cy + 12), (cx - 1, cy + 10), (cx - 11, cy + 10)])

        # السقف (مفتوح أو مقفول)
        if not self.open_roof:
            if self.pointed_nose:
                roof_rect = pygame.Rect(cx - 14, cy - 9, 16, 18)
            else:
                roof_rect = pygame.Rect(cx - 19, cy - 10, 24, 20)
            pygame.draw.rect(surf, light_shade, roof_rect, border_radius=4)
            pygame.draw.rect(surf, dark_shade, roof_rect, 1, border_radius=4)
            if not self.pointed_nose:
                pygame.draw.line(surf, dark_shade, (cx - 15, cy - 8), (cx + 2, cy - 8), 1)
                pygame.draw.line(surf, dark_shade, (cx - 15, cy + 8), (cx + 2, cy + 8), 1)
        else:
            cockpit_rect = pygame.Rect(cx - 13, cy - 9, 15, 18)
            pygame.draw.rect(surf, (42, 34, 30), cockpit_rect, border_radius=4)
            pygame.draw.rect(surf, (20, 20, 22), cockpit_rect, 1, border_radius=4)
            pygame.draw.rect(surf, (75, 62, 55), (cx - 10, cy - 7, 6, 5), border_radius=2)
            pygame.draw.rect(surf, (75, 62, 55), (cx - 10, cy + 2, 6, 5), border_radius=2)
            pygame.draw.circle(surf, (25, 25, 28), (cx - 1, cy - 4), 2)

        # الجناح الخلفي (الأسود)
        if self.has_spoiler:
            spoiler_rect = pygame.Rect(cx - 33, cy - 16, 6, 32)
            pygame.draw.rect(surf, (10, 10, 12), spoiler_rect, border_radius=2)
            pygame.draw.rect(surf, (25, 25, 30), spoiler_rect, 1, border_radius=2)

        # المصابيح الأمامية والخلفية
        headlight_x = cx + 28
        pygame.draw.ellipse(surf, (255, 248, 210), (headlight_x, cy - 11, 4, 5))
        pygame.draw.ellipse(surf, (255, 248, 210), (headlight_x, cy + 6, 4, 5))

        pygame.draw.rect(surf, (215, 35, 35), (cx - 31, cy - 11, 2, 5), border_radius=1)
        pygame.draw.rect(surf, (215, 35, 35), (cx - 31, cy + 6, 2, 5), border_radius=1)

        return surf

    def draw(self, surface):
        """رسم السيارة مع التدوير والتحجيم وكتابة نوعها فوقها."""
        sprite = self._render_base_surface()
        if self.scale != 1.0 or self.angle != 0:
            sprite = pygame.transform.rotozoom(sprite, -self.angle, self.scale)
        rect = sprite.get_rect(center=(int(self.x), int(self.y)))
        surface.blit(sprite, rect)

        # شارة اسم نوع السيارة فوقها
        font = self._get_label_font()
        txt_surf = font.render(self._short_label(), True, (255, 255, 255))
        y_offset = max(24, int(26 * self.scale))
        txt_rect = txt_surf.get_rect(center=(int(self.x), int(self.y) - y_offset))

        bg_rect = txt_rect.inflate(8, 4)
        pygame.draw.rect(surface, (20, 24, 33), bg_rect, border_radius=4)
        pygame.draw.rect(surface, (220, 220, 220), bg_rect, 1, border_radius=4)
        surface.blit(txt_surf, txt_rect)


def draw_car(surface, vehicle_type, x, y, color=None, angle=0.0, scale=1.0):
    """دالة توافقية يستدعيها animation.py لرسم السيارة المتحركة."""
    car = Car(x, y, car_type=vehicle_type, color=color, angle=angle, scale=scale)
    car.draw(surface)