"""
Smart Parking Management System — main application.

Runs the full end-to-end demo:
    arrival -> recognition -> allocation -> pathfinding -> animation -> stats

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
from src.graphics.parking_view import ParkingView
from src.graphics.ui import UIPanel
from src.graphics.animation import MovingVehicle

# Demo pacing (seconds between arrivals)
ARRIVAL_INTERVAL = 3.0
# Duration tiers weights: mostly SHORT to exercise tier transitions
TIER_WEIGHTS = {"SHORT": 0.5, "MEDIUM": 0.3, "LONG": 0.2}


def main():
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("Smart Parking Management System")
    clock = pygame.time.Clock()

    state = ParkingState()
    controller = SimulationController(
        state, use_recognition=True)
    view = ParkingView(screen)
    panel = UIPanel(screen)

    movers = []          # active MovingVehicle objects
    pending_arrivals = []  # (MovingVehicle, slot_id, vehicle_id) awaiting park
    next_arrival = 1.5
    sim_time = 0.0

    running = True
    while running:
        dt = clock.tick(FPS) / 1000.0
        sim_time += dt

        # ── events ────────────────────────────────────────────────────
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    # Manual spawn
                    _spawn(controller, movers, pending_arrivals)
                elif event.key == pygame.K_ESCAPE:
                    running = False

        # ── simulation updates ─────────────────────────────────────────
        controller.tick(dt)
        controller.auto_departures(max_parked_seconds=35.0)

        # Scheduled arrivals
        if sim_time >= next_arrival and len(controller.state.vehicles) < 29:
            _spawn(controller, movers, pending_arrivals)
            next_arrival = sim_time + ARRIVAL_INTERVAL

        # Advance animations
        for mv in movers[:]:
            mv.update(dt)
        # Remove finished movers (they have "arrived": car is parked,
        # and the parked-car rendering takes over)
        movers[:] = [mv for mv in movers if not mv.finished]

        # ── render ────────────────────────────────────────────────────
        view.draw(state, sim_time)
        for mv in movers:
            mv.draw(screen)
        panel.draw(state, sim_time, controller.last_event)

        pygame.display.flip()

    pygame.quit()


def _spawn(controller, movers, pending_arrivals):
    """Spawn one vehicle through the full pipeline and start its animation."""
    tier = random.choices(
        list(TIER_WEIGHTS.keys()),
        weights=list(TIER_WEIGHTS.values()))[0]
    result = controller.spawn_vehicle(duration_tier=tier)
    if result.get("success") and result.get("path"):
        mv = MovingVehicle(result["path"],
                           result["vehicle_type"],
                           result["vehicle_id"])
        movers.append(mv)


if __name__ == "__main__":
    main()
