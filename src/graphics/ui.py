"""
UI side panel (Phase 3 G4) — controls, live stats, analytics, event log,
hover/pin info, and sparklines. Reads from ParkingState and controller
analytics; never mutates either.
"""

import pygame
from typing import Optional, List, Dict

from src.common.constants import (
    VEHICLE_TYPES, DURATION_TIERS, SECTION_COLORS, TIER_FILL_COLORS,
    TEXT_COLOR, PANEL_BG_COLOR,
    SEDAN, SUV, SPORT, SHORT, MEDIUM, LONG,
)
from src.common.state import ParkingState
from src.graphics.layout import PANEL_LEFT, PANEL_WIDTH, ROWS, CELL_SIZE

_PANEL_GREY = (160, 165, 175)
_ACCENT = (90, 170, 255)


class UIPanel:
    """Right-hand side panel: stats, controls state, log, analytics."""

    def __init__(self, screen: pygame.Surface):
        self.screen = screen
        self.panel_rect = pygame.Rect(PANEL_LEFT, 0, PANEL_WIDTH, ROWS * CELL_SIZE)
        self.font_title = pygame.font.SysFont("consolas", 14, bold=True)
        self.font_body  = pygame.font.SysFont("consolas", 12)
        self.font_small = pygame.font.SysFont("consolas", 10)
        self.event_log = []            # (kind, text); kind: arrival/departure/overflow/error/info

    # ------------------------------------------------------------------
    def push_event(self, kind: str, text: str) -> None:
        self.event_log.append((kind, text))
        self.event_log = self.event_log[-20:]

    # ------------------------------------------------------------------
    def draw(self, state: ParkingState, current_time: float,
             last_event: Optional[str] = None,
             paused: bool = False, speed: float = 1.0,
             hover: Optional[dict] = None, pinned: Optional[dict] = None,
             analytics=None, show_recognition: bool = False,
             decision_log: Optional[List[str]] = None,
             last_prediction: Optional[Dict] = None) -> None:
        pygame.draw.rect(self.screen, PANEL_BG_COLOR, self.panel_rect)
        pygame.draw.line(self.screen, (80, 85, 95),
                         (PANEL_LEFT, 0), (PANEL_LEFT, ROWS * CELL_SIZE), 2)

        x = PANEL_LEFT + 10
        y = 10
        y = self._title(x, y, "SMART PARKING")
        y = self._title(x, y, "SYSTEM")
        status = "PAUSED" if paused else f"x{speed:g}"
        y = self._row(x, y, "State", status, (230, 190, 60) if paused else _ACCENT)
        y += 6
        y = self._divider(x, y)

        if show_recognition and last_prediction:
            y = self.draw_prediction_inspector(x, y, last_prediction)

        stats = state.stats()
        y = self._row(x, y, "Total slots", str(stats["total_slots"]))
        y = self._row(x, y, "Free",   str(stats["free"]),   (100, 220, 100))
        y = self._row(x, y, "Occ.",   str(stats["occupied"]), (220, 100, 100))
        y = self._row(x, y, "Oflow",  str(stats["overflow"]), (230, 190, 60))
        y = self._row(x, y, "Veh.",   str(stats["active_vehicles"]))
        y += 4

        # Per-section occupancy bars
        y = self._label(x, y, "SECTIONS", bold=True)
        for section in VEHICLE_TYPES:
            sec = stats["per_section"][section]
            y = self._occupancy_bar(x, y, section, sec["occupied"],
                                    sec["total"], sec["overflow"])
        y += 4
        y = self._divider(x, y)

        # Analytics (A5)
        if analytics is not None:
            m = analytics.metrics()
            y = self._label(x, y, "ANALYTICS", bold=True)
            y = self._row(x, y, "Arr/min", f"{m['arrivals_per_min']:.1f}")
            y = self._row(x, y, "Occ%", f"{m['occupancy_pct']:.0f}")
            y = self._row(x, y, "Avg park", f"{m['avg_park_duration']:.0f}s")
            y = self._row(x, y, "Oflow%", f"{m['overflow_rate']:.0f}", (230, 190, 60))
            y = self._row(x, y, "Mispred%",
                          f"{m['misclassification_rate']:.0f}",
                          (220, 120, 120) if m["misclassification_rate"] > 0 else None)
            y += 4
            y = self._sparkline(x, y, "Occupancy", analytics.series("occupancy_pct"), 0.0, 100.0)
            y = self._sparkline(x, y, "Arrivals/min", analytics.series("arrivals_per_min"))
            y += 4
            y = self._divider(x, y)

        # Pinned slot info (G3)
        if pinned:
            y = self._label(x, y, "PINNED SLOT", bold=True)
            y = self._pin_info(x, y, pinned)
            y += 4
            y = self._divider(x, y)

        # Tier color legend
        y = self._label(x, y, "TIER COLORS", bold=True)
        tier_names = {SHORT: "Short  (<10s)", MEDIUM: "Medium (<20s)", LONG: "Long   (<30s)"}
        for tier in DURATION_TIERS:
            fill = TIER_FILL_COLORS[tier]
            pygame.draw.rect(self.screen, fill,
                             pygame.Rect(x, y, 14, 14))
            pygame.draw.rect(self.screen, (160, 160, 160),
                             pygame.Rect(x, y, 14, 14), 1)
            lbl = self.font_small.render(tier_names[tier], True, TEXT_COLOR)
            self.screen.blit(lbl, (x + 18, y + 1))
            y += 16

        # Simulation clock + shortcuts
        y += 6
        y = self._divider(x, y)
        y = self._row(x, y, "Time", f"{current_time:.1f}s")
        y = self._hint(x, y, "SPACE spawn  P pause  S strat")
        y = self._hint(x, y, "+/- speed   R reset cam")
        y = self._hint(x, y, "drag/wheel  pan/zoom")

        # Event log
        if last_event:
            self.push_event("info", last_event)
        if self.event_log:
            y += 4
            y = self._divider(x, y)
            y = self._label(x, y, "EVENT LOG", bold=True)
            colors = {"arrival": (140, 220, 140), "departure": (160, 180, 210),
                      "overflow": (230, 190, 60), "error": (230, 110, 110),
                      "info": (200, 200, 150)}
            for kind, text in self.event_log[-8:]:
                for ln in self._wrap(text, 24)[:1]:
                    surf = self.font_small.render(ln, True, colors.get(kind, (200, 200, 150)))
                    self.screen.blit(surf, (x, y))
                    y += 12
                    if y > self.panel_rect.bottom - 14:
                        break

        # Phase 4.1: Agent Inspector (AI Inspector)
        y += 10
        y = self._divider(x, y)
        y = self._label(x, y, "AI AGENT INSPECTOR", bold=True)
        y = self._row(x, y, "ID", "ParkAgent-01")
        y = self._row(x, y, "Goal", "min entry_dist")
        if decision_log:
            for text in decision_log[-4:]:
                for ln in self._wrap(text, 26):
                    surf = self.font_small.render(ln, True, (200, 220, 150))
                    self.screen.blit(surf, (x, y))
                    y += 12
                    if y > self.panel_rect.bottom - 14:
                        break

        # Hover tooltip (drawn last, on top, near the mouse)
        if hover:
            self._tooltip(hover)

    def draw_prediction_inspector(self, x, y, prediction: Optional[Dict]) -> int:
        """
        Phase 5.1: Pattern Recognition Inspector.
        Draws the recognition result details.
        """
        if not prediction or "vehicle_type" not in prediction:
            return y

        y = self._divider(x, y)
        y = self._label(x, y, "PRED. INSPECTOR", bold=True)

        # Predicted type + confidence
        v_type = prediction.get("vehicle_type", "N/A")
        conf = prediction.get("confidence", 0.0)
        y = self._row(x, y, "Type", v_type, SECTION_COLORS.get(v_type, TEXT_COLOR))
        y = self._row(x, y, "Conf", f"{conf:.2%}")

        # Probabilities
        probs = prediction.get("probabilities", {})
        if probs:
            y = self._label(x, y, "PROBABILITIES")
            for cls in ["SEDAN", "SUV", "SPORT"]:
                p = probs.get(cls, 0.0)
                # Simple progress bar
                bar_w = 60
                fill = int(bar_w * p)
                pygame.draw.rect(self.screen, (50, 54, 62), pygame.Rect(x + 50, y + 2, bar_w, 8))
                pygame.draw.rect(self.screen, SECTION_COLORS.get(cls, (200, 200, 200)), pygame.Rect(x + 50, y + 2, fill, 8))

                lbl = self.font_small.render(cls[:3], True, _PANEL_GREY)
                self.screen.blit(lbl, (x, y))
                y += 12

        return y + 6
    def _occupancy_bar(self, x, y, section, occupied, total, overflow):
        color = SECTION_COLORS[section]
        lbl = self.font_body.render(f"{section}", True, color)
        self.screen.blit(lbl, (x, y))
        bar_w = PANEL_WIDTH - 24
        bar_x, bar_y = x, y + 14
        pygame.draw.rect(self.screen, (50, 54, 62),
                         pygame.Rect(bar_x, bar_y, bar_w, 8))
        fill_w = int(bar_w * occupied / total) if total else 0
        pygame.draw.rect(self.screen, color,
                         pygame.Rect(bar_x, bar_y, fill_w, 8))
        if overflow:
            pygame.draw.rect(self.screen, (230, 190, 60),
                             pygame.Rect(bar_x, bar_y, fill_w, 8), 1)
        pct = self.font_small.render(f"{occupied}/{total}", True, _PANEL_GREY)
        self.screen.blit(pct, (bar_x + bar_w - 46, y - 1))
        return y + 26

    def _sparkline(self, x, y, name, values, vmin=None, vmax=None):
        """Mini line chart of a metric's recent samples."""
        if not values:
            return y + 26
        if vmin is None:
            vmin = min(values)
        if vmax is None:
            vmax = max(values)
        if vmax <= vmin:
            vmax = vmin + 1.0
        lbl = self.font_small.render(name, True, _PANEL_GREY)
        self.screen.blit(lbl, (x, y))
        w = PANEL_WIDTH - 24
        h = 18
        pts = []
        n = len(values)
        for i, v in enumerate(values):
            px = x + int(w * i / max(1, n - 1))
            py = y + 4 + h - int(h * (v - vmin) / (vmax - vmin))
            pts.append((px, py))
        if len(pts) >= 2:
            pygame.draw.lines(self.screen, _ACCENT, False, pts, 1)
        return y + 4 + h + 6

    def _pin_info(self, x, y, p):
        y = self._row(x, y, "Slot", p["slot_id"])
        y = self._row(x, y, "Tier", p["configured_tier"])
        y = self._row(x, y, "Section", p["section"])
        if p.get("occupied"):
            y = self._row(x, y, "Vehicle", p["vehicle_id"], SECTION_COLORS.get(p["vehicle_type"]))
            y = self._row(x, y, "Type", p["vehicle_type"])
            if p.get("true_type") and p["true_type"] != p["vehicle_type"]:
                y = self._row(x, y, "True", p["true_type"], (230, 110, 110))
            y = self._row(x, y, "Conf", f"{p.get('confidence', 1.0):.0%}")
            y = self._row(x, y, "Parked", f"{p.get('elapsed', 0):.0f}s")
            if p.get("is_overflow"):
                y = self._row(x, y, "Overflow", "yes", (230, 190, 60))
        else:
            y = self._row(x, y, "Vehicle", "-")
        return y

    def _tooltip(self, hover):
        """Small floating box near the mouse with hover info."""
        mx, my = pygame.mouse.get_pos()
        # Only tooltips over the lot area
        if mx >= PANEL_LEFT - 10:
            return
        lines = [f"Slot {hover['slot_id']}"]
        if hover.get("occupied"):
            lines += [f"{hover['vehicle_id']} {hover['vehicle_type']}",
                      f"conf {hover.get('confidence', 1.0):.0%}  {hover.get('elapsed', 0):.0f}s"]
        else:
            lines += [f"free ({hover['configured_tier']})"]
        w = max(self.font_small.size(ln)[0] for ln in lines) + 10
        h = len(lines) * 14 + 8
        tx = min(mx + 12, PANEL_LEFT - w - 4)
        ty = max(4, my - h - 8)
        box = pygame.Rect(tx, ty, w, h)
        pygame.draw.rect(self.screen, (25, 28, 35), box)
        pygame.draw.rect(self.screen, (90, 95, 105), box, 1)
        for i, ln in enumerate(lines):
            surf = self.font_small.render(ln, True, TEXT_COLOR)
            self.screen.blit(surf, (tx + 5, ty + 4 + i * 14))

    # ------------------------------------------------------------------
    # Text helpers
    # ------------------------------------------------------------------
    def _title(self, x, y, text):
        surf = self.font_title.render(text, True, (200, 220, 255))
        self.screen.blit(surf, (x, y))
        return y + 18

    def _divider(self, x, y):
        pygame.draw.line(self.screen, (80, 85, 95),
                         (x, y), (x + PANEL_WIDTH - 20, y), 1)
        return y + 6

    def _row(self, x, y, label, value, color=None):
        c = color or TEXT_COLOR
        lbl = self.font_body.render(f"{label}:", True, _PANEL_GREY)
        val = self.font_body.render(value, True, c)
        self.screen.blit(lbl, (x, y))
        self.screen.blit(val, (x + PANEL_WIDTH - 40, y))
        return y + 16

    def _label(self, x, y, text, bold=False):
        font = self.font_title if bold else self.font_body
        surf = font.render(text, True, TEXT_COLOR)
        self.screen.blit(surf, (x, y))
        return y + 18

    def _hint(self, x, y, text):
        surf = self.font_small.render(text, True, (110, 115, 125))
        self.screen.blit(surf, (x, y))
        return y + 12

    def _wrap(self, text, width):
        words, lines, line = text.split(), [], []
        for w in words:
            if len(" ".join(line + [w])) > width:
                lines.append(" ".join(line))
                line = [w]
            else:
                line.append(w)
        if line:
            lines.append(" ".join(line))
        return lines
