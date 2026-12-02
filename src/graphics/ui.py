"""
UI side panel — live statistics overlay shown to the right of the lot.
Reads from ParkingState; never mutates it.
"""

from typing import Optional
import pygame

from src.common.constants import (
    BASE_VEHICLE_TYPES,
    DURATION_TIERS,
    LONG,
    MEDIUM,
    PANEL_BG_COLOR,
    SECTION_COLORS,
    SHORT,
    TEXT_COLOR,
    TIER_FILL_COLORS,
)
from src.common.state import ParkingState


class UIPanel:
    """Side panel showing totals, per-section counts, and a legend."""

    def __init__(self, screen: pygame.Surface, panel_width: int = 240):
        self.screen = screen
        self.panel_width = panel_width
        self.panel_left = max(0, screen.get_width() - self.panel_width)
        self.panel_height = screen.get_height()
        self.panel_rect = pygame.Rect(
            self.panel_left, 0, self.panel_width, self.panel_height
        )
        self.font_title = pygame.font.SysFont("consolas", 14, bold=True)
        self.font_body = pygame.font.SysFont("consolas", 12)
        self.font_small = pygame.font.SysFont("consolas", 10)

    def draw(
        self,
        state: ParkingState,
        current_time: float,
        last_event: Optional[str] = None,
    ) -> None:
        self.panel_width = 240
        self.panel_left = max(0, self.screen.get_width() - self.panel_width)
        self.panel_height = self.screen.get_height()
        self.panel_rect = pygame.Rect(
            self.panel_left, 0, self.panel_width, self.panel_height
        )

        pygame.draw.rect(self.screen, PANEL_BG_COLOR, self.panel_rect)
        pygame.draw.line(
            self.screen,
            (80, 85, 95),
            (self.panel_left, 0),
            (self.panel_left, self.panel_height),
            2,
        )

        x = self.panel_left + 12
        y = 12
        y = self._title(x, y, "SMART PARKING")
        y = self._title(x, y, "SYSTEM")
        y += 6
        y = self._divider(x, y)

        stats = state.stats()
        y = self._row(x, y, "Total slots", str(stats["total_slots"]))
        y = self._row(x, y, "Free", str(stats["free"]), (100, 220, 100))
        y = self._row(x, y, "Occ.", str(stats["occupied"]), (220, 100, 100))
        y = self._row(x, y, "Oflow", str(stats["overflow"]), (230, 190, 60))
        y = self._row(x, y, "Veh.", str(stats["active_vehicles"]))
        y += 4
        y = self._divider(x, y)

        for section in BASE_VEHICLE_TYPES:
            sec = stats["per_section"].get(section, {"free": 0, "occupied": 0})
            color = SECTION_COLORS[section]
            y = self._section_header(x, y, section, color)
            y = self._row(x + 8, y, "Free", str(sec["free"]), (120, 220, 120))
            y = self._row(x + 8, y, "Occ.", str(sec["occupied"]), (220, 120, 120))
        y += 4
        y = self._divider(x, y)

        y = self._label(x, y, "TIER COLORS", bold=True)
        tier_names = {
            SHORT: "Short  (<10s)",
            MEDIUM: "Medium (<20s)",
            LONG: "Long   (<30s)",
        }
        for tier in DURATION_TIERS:
            fill = TIER_FILL_COLORS[tier]
            border = (160, 160, 160)
            pygame.draw.rect(self.screen, fill, pygame.Rect(x, y, 14, 14))
            pygame.draw.rect(self.screen, border, pygame.Rect(x, y, 14, 14), 1)
            lbl = self.font_small.render(tier_names[tier], True, TEXT_COLOR)
            self.screen.blit(lbl, (x + 18, y + 1))
            y += 16

        y += 6
        y = self._divider(x, y)
        y = self._row(x, y, "Time", f"{current_time:.1f}s")

        if last_event:
            y += 4
            words = last_event.split()
            line, lines = [], []
            for w in words:
                if len(" ".join(line + [w])) > 22:
                    lines.append(" ".join(line))
                    line = [w]
                else:
                    line.append(w)
            if line:
                lines.append(" ".join(line))
            for ln in lines[-5:]:
                surf = self.font_small.render(ln, True, (200, 200, 150))
                self.screen.blit(surf, (x, y))
                y += 13

    def _title(self, x, y, text):
        surf = self.font_title.render(text, True, (200, 220, 255))
        self.screen.blit(surf, (x, y))
        return y + 18

    def _divider(self, x, y):
        pygame.draw.line(
            self.screen,
            (80, 85, 95),
            (x, y),
            (x + self.panel_width - 24, y),
            1,
        )
        return y + 6

    def _row(self, x, y, label, value, color=None):
        c = color or TEXT_COLOR
        lbl = self.font_body.render(f"{label}:", True, (160, 165, 175))
        val = self.font_body.render(value, True, c)
        self.screen.blit(lbl, (x, y))
        self.screen.blit(val, (self.panel_left + self.panel_width - 42, y))
        return y + 16

    def _label(self, x, y, text, bold=False):
        font = self.font_title if bold else self.font_body
        surf = font.render(text, True, TEXT_COLOR)
        self.screen.blit(surf, (x, y))
        return y + 18

    def _section_header(self, x, y, section, color):
        surf = self.font_body.render(section, True, color)
        self.screen.blit(surf, (x, y))
        return y + 16