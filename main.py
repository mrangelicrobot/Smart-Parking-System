"""
Smart Parking Management System — main application (Phase 3).

Runs the full end-to-end demo:
    arrival -> recognition -> allocation -> pathfinding -> animation -> stats

Phase 3 additions:
  - Camera pan/zoom over the lot (arrows/drag, mouse wheel, R to reset)
  - Pause/resume (P), simulation speed x0.5..x4 (+/- keys)
  - Manual spawn (SPACE), Reset (CTRL+R)
  - Mouse hover tooltips and slot pinning (click)
  - Toggleable overlays (slot IDs, paths, recognition, night mode)

Run:  python main.py
"""

import sys
from pathlib import Path

# Ensure project root is importable when run as a script
sys.path.insert(0, str(Path(__file__).parent))

import random
import pygame

from src.common.constants import (
    VEHICLE_TYPES, DURATION_TIERS, FPS,
    WINDOW_WIDTH, WINDOW_HEIGHT, TEXT_COLOR,
)
from src.common.state import ParkingState
from src.integration.controller import SimulationController
from src.graphics.camera import Camera
from src.graphics.parking_view import ParkingView
from src.graphics.ui import UIPanel
from src.graphics.interaction import InteractionManager
from src.graphics.animation import MovingVehicle
from src.graphics.layout import PANEL_LEFT, ROWS, CELL_SIZE
from src.graphics.lighting import Lighting

# Demo pacing (seconds between arrivals)
ARRIVAL_INTERVAL = 3.0
# Duration tiers weights: mostly SHORT to exercise tier transitions
TIER_WEIGHTS = {"SHORT": 0.5, "MEDIUM": 0.3, "LONG": 0.2}

SPEED_STEPS = [0.5, 1.0, 2.0, 4.0]


def main():
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("Smart Parking Management System")
    clock = pygame.time.Clock()

    state = ParkingState()
    controller = SimulationController(state, use_recognition=True)
    camera = Camera(PANEL_LEFT, ROWS * CELL_SIZE,
                    PANEL_LEFT, ROWS * CELL_SIZE)
    view = ParkingView(screen, camera)
    panel = UIPanel(screen)
    interaction = InteractionManager(camera, view, state)
    lighting = Lighting()

    movers = []          # active MovingVehicle objects
    next_arrival = 1.5
    sim_time = 0.0
    paused = False
    speed_idx = 1        # SPEED_STEPS[1] == 1.0
    mouse_pos = (0, 0)
    dragging = False
    drag_last = (0, 0)

    def _spawn():
        tier = random.choices(
            list(TIER_WEIGHTS.keys()),
            weights=list(TIER_WEIGHTS.values()))[0]
        result = controller.spawn_vehicle(duration_tier=tier)
        if result.get("success") and result.get("path"):
            mv = MovingVehicle(result["path"],
                               result["vehicle_type"],
                               result["vehicle_id"])
            movers.append(mv)

    running = True
    while running:
        raw_dt = clock.tick(FPS) / 1000.0
        dt = 0.0 if paused else raw_dt * SPEED_STEPS[speed_idx]
        sim_time += dt

        # ── events ────────────────────────────────────────────────────
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    _spawn()
                elif event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_p:
                    paused = not paused
                elif event.key == pygame.K_PLUS or event.key == pygame.K_EQUALS:
                    speed_idx = min(len(SPEED_STEPS) - 1, speed_idx + 1)
                elif event.key == pygame.K_MINUS:
                    speed_idx = max(0, speed_idx - 1)
                elif event.key == pygame.K_r and event.mod & pygame.KMOD_CTRL:
                    # Full reset: fresh state, clear movers
                    state.__init__()
                    controller.__init__(state, use_recognition=True)
                    movers.clear()
                    sim_time = 0.0
                    next_arrival = 1.5
                elif event.key == pygame.K_r:
                    camera.reset()
                elif event.key == pygame.K_s:
                    # Toggle allocation strategy (Phase 4.3)
                    s = "demand" if controller.allocation_strategy == "baseline" else "baseline"
                    controller.allocation_strategy = s
                    controller.last_event = f"Strategy: {s.upper()}"
            elif event.type == pygame.MOUSEWHEEL:
                if event.x or event.y:
                    camera.zoom_at(mouse_pos,
                                   1.1 if event.y > 0 else 1 / 1.1)
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    # Click: pin/unpin slot, else start camera drag
                    if not interaction.click(mouse_pos):
                        dragging = True
                        drag_last = event.pos
                elif event.button == 3:
                    dragging = True
                    drag_last = event.pos
            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button in (1, 3):
                    dragging = False
            elif event.type == pygame.MOUSEMOTION:
                mouse_pos = event.pos
                if dragging:
                    camera.pan(drag_last[0] - event.pos[0],
                               drag_last[1] - event.pos[1])
                    drag_last = event.pos

        # Keyboard pan (per-frame, keys held)
        pan_speed = 400 * raw_dt
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]:
            camera.pan(-pan_speed, 0)
        if keys[pygame.K_RIGHT]:
            camera.pan(pan_speed, 0)
        if keys[pygame.K_UP]:
            camera.pan(0, -pan_speed)
        if keys[pygame.K_DOWN]:
            camera.pan(0, pan_speed)

        # ── simulation updates ────────────────────────────────────────
        if not paused:
            controller.tick(dt)
            controller.auto_departures(max_parked_seconds=35.0)

            # Scheduled arrivals
            if sim_time >= next_arrival and len(controller.state.vehicles) < 29:
                _spawn()
                next_arrival = sim_time + ARRIVAL_INTERVAL

            # Advance animations
            for mv in movers[:]:
                mv.update(dt)
            movers[:] = [mv for mv in movers if not mv.finished]

        # ── render ────────────────────────────────────────────────────
        lighting.update(dt)
        light_level = lighting.darkness

        view.draw(state, sim_time, movers=movers,
                  highlight_slot=interaction.pinned_slot,
                  light_level=light_level)
        hover = interaction.update_hover(mouse_pos, controller.clock)
        panel.draw(state, sim_time, controller.last_event,
                  paused=paused, speed=SPEED_STEPS[speed_idx],
                  hover=hover, pinned=interaction.pinned_info(controller.clock),
                  analytics=controller.analytics,
                  decision_log=controller.decision_log,
                  show_recognition=True,
                  last_prediction=getattr(controller, 'last_prediction', None))

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
