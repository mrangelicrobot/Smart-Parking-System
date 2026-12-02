"""
Parking lot view matching the 3-row horizontal layout with entrance (IN)
and exit (OUT) on the left side and the U-turn on the right side,
as sketched in the reference diagram.
"""

import hashlib
import pygame
from src.graphics.car import Car

COLOR_GRASS = (110, 165, 80)
COLOR_ROAD = (48, 52, 65)
COLOR_LANE = (240, 240, 240)
COLOR_TEXT = (255, 255, 255)

LOT_WIDTH = 1320
LOT_HEIGHT = 780
PANEL_WIDTH = 240
DEFAULT_SCREEN_WIDTH = LOT_WIDTH + PANEL_WIDTH  # 1560
DEFAULT_SCREEN_HEIGHT = LOT_HEIGHT              # 780

# المدخل والمخرج على اليسار، وحرف الـ U على اليمين
U_COL_X = 1195.0
UPPER_LANE_Y = 250.0
LOWER_LANE_Y = 505.0

ENTRANCE_POINT = (75.0, LOWER_LANE_Y)  # مدخل (يسار - حارة سفلية)
EXIT_POINT = (75.0, UPPER_LANE_Y)      # مخرج (يسار - حارة علوية)

BORDER_COLORS = {
    "SPORT": (231, 76, 60),
    "SUV": (46, 204, 113),
    "SEDAN": (52, 152, 219),
    "HYBRID_SPORT_SEDAN": (155, 89, 182),
    "HYBRID_SUV_SPORT": (230, 126, 34),
    "HYBRID_SEDAN_CABRIO": (26, 188, 156),
    "HYBRID_SUV_CABRIO": (241, 196, 15),
    "HYBRID_SUV_OPEN": (149, 165, 166),
}

TIME_BG_COLORS = {
    "SHORT": (250, 250, 250),
    "MEDIUM": (140, 140, 140),
    "LONG": (40, 40, 40),
}

SPOT_WIDTH = 60
SPOT_HEIGHT = 110


def vehicle_color(vehicle_id: str) -> tuple:
    digest = hashlib.md5(str(vehicle_id).encode("utf-8")).digest()
    return (
        65 + (digest[0] % 175),
        65 + (digest[1] % 175),
        65 + (digest[2] % 175),
    )


class ParkingSpot:
    def __init__(self, x, y, width, height, category, time_type="SHORT", spot_id=""):
        self.rect = pygame.Rect(x, y, width, height)
        self.category = str(category).upper()
        self.time_type = str(time_type).upper()
        self.spot_id = spot_id
        self.is_occupied = False
        self.car = None
        self.remaining_label = ""

    def draw(self, surface):
        bg_color = TIME_BG_COLORS.get(self.time_type, (250, 250, 250))
        if self.is_occupied:
            bg_color = (120, 50, 50)

        pygame.draw.rect(surface, bg_color, self.rect)
        border_col = BORDER_COLORS.get(self.category, (255, 255, 255))
        pygame.draw.rect(surface, border_col, self.rect, 3)

        if self.is_occupied and self.car:
            self.car.draw(surface)
            if self.remaining_label:
                badge_font = pygame.font.SysFont(None, 16, bold=True)
                txt = badge_font.render(self.remaining_label, True, (255, 240, 120))
                pygame.draw.rect(
                    surface,
                    (20, 24, 33),
                    pygame.Rect(self.rect.x + 10, self.rect.bottom - 18, 40, 15),
                    border_radius=3,
                )
                surface.blit(txt, (self.rect.x + 15, self.rect.bottom - 17))


class ParkingView:
    def __init__(self, screen_or_width, screen_height=DEFAULT_SCREEN_HEIGHT):
        if isinstance(screen_or_width, pygame.Surface):
            self.surface = screen_or_width
            self.width = screen_or_width.get_width()
            self.height = screen_or_width.get_height()
        else:
            self.surface = None
            self.width = screen_or_width
            self.height = screen_height

        self.spots = []
        self._slot_lookup = {}
        self.arrived_vehicles = {}
        self.initialize_spots()

    def initialize_spots(self):
        self.spots.clear()
        self._slot_lookup.clear()

        slot_sequence = [
            ("SHORT", 1), ("SHORT", 2), ("SHORT", 3),
            ("MEDIUM", 1), ("MEDIUM", 2), ("MEDIUM", 3), ("MEDIUM", 4),
            ("LONG", 1), ("LONG", 2), ("LONG", 3),
        ]

        rows_config = [
            ("SEDAN", 65),
            ("SUV", 320),
            ("SPORT", 575),
        ]

        for category, y in rows_config:
            for idx, (tier, num) in enumerate(slot_sequence):
                x = 175 + (idx * 75)
                slot_id = f"{category}-{tier}-{num:02d}"
                spot = ParkingSpot(
                    x, y, SPOT_WIDTH, SPOT_HEIGHT,
                    category=category, time_type=tier, spot_id=slot_id,
                )
                self.spots.append(spot)
                self._slot_lookup[slot_id] = spot

    def get_spot(self, slot_id):
        if slot_id in self._slot_lookup:
            return self._slot_lookup[slot_id]
        parts = str(slot_id).split("-")
        if len(parts) >= 2:
            prefix = f"{parts[0].upper()}-{parts[1].upper()}-"
            for s in self.spots:
                if str(s.spot_id).startswith(prefix):
                    return s
        return None

    def mark_vehicle_arrived(
        self,
        vehicle_id: str,
        slot_id: str,
        car_type: str,
        remaining_seconds: float = 0.0,
    ):
        if vehicle_id and slot_id:
            self.arrived_vehicles[vehicle_id] = (
                slot_id,
                str(car_type).upper(),
                max(0.0, float(remaining_seconds)),
            )

    def update_vehicle_timer(self, vehicle_id: str, remaining_seconds: float):
        if vehicle_id in self.arrived_vehicles:
            slot_id, car_type, _ = self.arrived_vehicles[vehicle_id]
            self.arrived_vehicles[vehicle_id] = (
                slot_id,
                car_type,
                max(0.0, float(remaining_seconds)),
            )

    def remove_parked_vehicle(self, vehicle_id: str):
        self.arrived_vehicles.pop(vehicle_id, None)

    def build_parking_route(self, slot_id) -> list:
        """
        الدخول من المدخل على اليسار (الحارة السفلية):
        - إذا كانت الخانة في الصف السفلي (SPORT): تسير يميناً إلى عمود الخانة ثم تنزل للخانة.
        - إذا كانت الخانة في الصف الأوسط (SUV) أو العلوي (SEDAN): تسير يميناً إلى حرف الـ U على اليمين،
          تلف صعوداً إلى الحارة العلوية، ثم تسير يساراً إلى عمود الخانة وتدخلها.
        """
        spot = self.get_spot(slot_id)
        if spot is None:
            return [ENTRANCE_POINT, (U_COL_X, LOWER_LANE_Y), (U_COL_X, UPPER_LANE_Y), EXIT_POINT]

        cx = float(spot.rect.centerx)
        cy = float(spot.rect.centery)

        if cy >= 565:
            # صف SPORT أسفل
            return [
                ENTRANCE_POINT,
                (cx, LOWER_LANE_Y),
                (cx, cy),
            ]
        elif cy >= 310:
            # صف SUV منتصف: لف عبر حرف الـ U لليمين وصعود للحارة العلوية ثم النزول للخانة
            return [
                ENTRANCE_POINT,
                (U_COL_X, LOWER_LANE_Y),
                (U_COL_X, UPPER_LANE_Y),
                (cx, UPPER_LANE_Y),
                (cx, cy),
            ]
        else:
            # صف SEDAN أعلى: لف عبر حرف الـ U لليمين وصعود للحارة العلوية ثم الصعود للخانة
            return [
                ENTRANCE_POINT,
                (U_COL_X, LOWER_LANE_Y),
                (U_COL_X, UPPER_LANE_Y),
                (cx, UPPER_LANE_Y),
                (cx, cy),
            ]

    def build_exit_route(self, slot_id) -> list:
        """
        الخروج من الخانة إلى المخرج على اليسار (الحارة العلوية):
        - من الخانة إلى أقرب حارة، ثم السير يساراً حتى المخرج (EXIT_POINT) على اليسار.
        """
        spot = self.get_spot(slot_id)
        if spot is None:
            return [(U_COL_X, UPPER_LANE_Y), EXIT_POINT]

        cx = float(spot.rect.centerx)
        cy = float(spot.rect.centery)

        if cy < 565:
            # صف SEDAN أو SUV: تخرج للحارة العلوية وتمشي يساراً للمخرج
            return [
                (cx, cy),
                (cx, UPPER_LANE_Y),
                EXIT_POINT,
            ]
        else:
            # صف SPORT أسفل: تخرج للحارة السفلية وتلف من حرف الـ U للحارة العلوية ثم يساراً للمخرج
            return [
                (cx, cy),
                (cx, LOWER_LANE_Y),
                (U_COL_X, LOWER_LANE_Y),
                (U_COL_X, UPPER_LANE_Y),
                EXIT_POINT,
            ]

    def _parked_angle_for_spot(self, spot: ParkingSpot) -> float:
        return 90.0 if spot.rect.centery < 310 else -90.0

    def _sync_with_state(self, state):
        for spot in self.spots:
            spot.is_occupied = False
            spot.car = None
            spot.remaining_label = ""

        for vid, (slot_id, car_type, rem_sec) in self.arrived_vehicles.items():
            spot = self.get_spot(slot_id)
            if spot is not None and not spot.is_occupied:
                spot.is_occupied = True
                spot.remaining_label = f"{int(rem_sec)}s"
                spot.car = Car(
                    spot.rect.centerx,
                    spot.rect.centery,
                    car_type=car_type,
                    color=vehicle_color(vid),
                    angle=self._parked_angle_for_spot(spot),
                    scale=0.95,
                )

    def _draw_lot_and_top_bar(self, surface):
        lot_rect = pygame.Rect(0, 0, LOT_WIDTH, self.height)
        pygame.draw.rect(surface, COLOR_GRASS, lot_rect)

        # الطريقان الأفقيان وحرف الـ U على اليمين
        pygame.draw.rect(surface, COLOR_ROAD, (50, 195, 1210, 110))
        pygame.draw.rect(surface, COLOR_ROAD, (50, 450, 1210, 110))
        pygame.draw.rect(surface, COLOR_ROAD, (1130, 195, 130, 365))

        # خطوط المسارات
        for lx in range(180, 1120, 75):
            pygame.draw.line(surface, COLOR_LANE, (lx, UPPER_LANE_Y), (lx + 35, UPPER_LANE_Y), 2)
            pygame.draw.line(surface, COLOR_LANE, (lx, LOWER_LANE_Y), (lx + 35, LOWER_LANE_Y), 2)

        # علامتا المخرج (OUT) في الأعلى يساراً والمدخل (IN) في الأسفل يساراً كما في الرسم
        pygame.draw.rect(surface, (192, 57, 43), pygame.Rect(54, 212, 50, 26), border_radius=4)
        pygame.draw.rect(surface, (39, 174, 96), pygame.Rect(54, 518, 50, 26), border_radius=4)
        io_font = pygame.font.SysFont(None, 20, bold=True)
        surface.blit(io_font.render("OUT", True, COLOR_TEXT), (64, 219))
        surface.blit(io_font.render("IN", True, COLOR_TEXT), (70, 525))

        for spot in self.spots:
            spot.draw(surface)

        # شريط المعلومات العلوي
        pygame.draw.rect(surface, (20, 24, 33), (0, 0, LOT_WIDTH, 50))
        font = pygame.font.SysFont(None, 24)

        total = len(self.spots)
        occupied = sum(1 for s in self.spots if s.is_occupied)
        sport_avail = sum(1 for s in self.spots if "SPORT" in s.category and not s.is_occupied)
        suv_avail = sum(1 for s in self.spots if "SUV" in s.category and not s.is_occupied)
        sedan_avail = sum(1 for s in self.spots if "SEDAN" in s.category and not s.is_occupied)

        info = (
            f"Sport: {sport_avail} | "
            f"SUV: {suv_avail} | "
            f"Sedan: {sedan_avail} | "
            f"Occupied: {occupied}/{total}"
        )
        surface.blit(font.render(info, True, COLOR_TEXT), (25, 15))

    def draw(self, state, sim_time=0.0):
        surface = self.surface or pygame.display.get_surface()
        self._sync_with_state(state)
        self._draw_lot_and_top_bar(surface)

    def update_and_draw(self, surface):
        self._draw_lot_and_top_bar(surface)