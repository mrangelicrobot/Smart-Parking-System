"""
Smart Parking Management System — main application.

Runs the full end-to-end demo:
    arrival (U-top IN) -> recognition -> allocation -> pathfinding ->
    parking with timer -> departure (U-bottom OUT) -> slot release

Run:  python main.py
"""

import random
import sys
from pathlib import Path
import pygame

sys.path.insert(0, str(Path(__file__).parent))

from src.common.constants import FPS
from src.common.state import ParkingState
from src.graphics.animation import MovingVehicle
from src.graphics.parking_view import (
    DEFAULT_SCREEN_HEIGHT,
    DEFAULT_SCREEN_WIDTH,
    ParkingView,
)
from src.graphics.ui import UIPanel
from src.integration.controller import SimulationController

ARRIVAL_INTERVAL = 2.5
TIER_WEIGHTS = {"SHORT": 0.45, "MEDIUM": 0.35, "LONG": 0.20}

# مدة وقوف السيارة بالثواني حسب نوع المدة
STAY_DURATIONS = {
    "SHORT": 6.0,
    "MEDIUM": 11.0,
    "LONG": 16.0,
}


def main():
    pygame.init()
    screen = pygame.display.set_mode((DEFAULT_SCREEN_WIDTH, DEFAULT_SCREEN_HEIGHT))
    pygame.display.set_caption("Smart Parking Management System")
    clock = pygame.time.Clock()

    state = ParkingState()
    controller = SimulationController(state, use_recognition=True)
    view = ParkingView(DEFAULT_SCREEN_WIDTH, DEFAULT_SCREEN_HEIGHT)
    panel = UIPanel(screen)

    movers = []            # سيارات في حالة دخول أو خروج حالية
    parked_timers = {}     # vehicle_id -> (start_park_time, stay_duration)
    departing_ids = set()  # سيارات بدأت الخروج ولا يجب إخراجها مرة أخرى
    finished_ids = set()   # سيارات غادرت بالكامل
    next_arrival = 1.0
    sim_time = 0.0

    running = True
    while running:
        dt = clock.tick(FPS) / 1000.0
        sim_time += dt

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    _spawn(controller, view, movers, finished_ids)
                elif event.key == pygame.K_ESCAPE:
                    running = False

        controller.tick(dt)

        # 1. وصول سيارات جديدة فقط إذا كانت هناك خانات متاحة فعلياً
        active_count = len(controller.state.vehicles)
        if sim_time >= next_arrival and active_count < len(view.spots):
            _spawn(controller, view, movers, finished_ids)
            next_arrival = sim_time + ARRIVAL_INTERVAL

        # 2. تحديث مؤقتات السيارات المركونة وإخراج من انتهى وقتها
        for vid, (start_t, duration) in list(parked_timers.items()):
            if vid in departing_ids or vid in finished_ids:
                continue

            veh = controller.state.vehicles.get(vid)
            if veh is None or not veh.assigned_slot_id:
                parked_timers.pop(vid, None)
                view.remove_parked_vehicle(vid)
                continue

            elapsed = sim_time - start_t
            remaining = max(0.0, duration - elapsed)
            view.update_vehicle_timer(vid, remaining)

            if elapsed >= duration:
                slot_id = veh.assigned_slot_id
                departing_ids.add(vid)
                parked_timers.pop(vid, None)
                view.remove_parked_vehicle(vid)

                exit_route = view.build_exit_route(slot_id)
                mv = MovingVehicle(
                    exit_route,
                    str(veh.vehicle_type).upper(),
                    vid,
                    speed=260.0,
                    pixel_path=True,
                )
                mv.target_slot_id = slot_id
                mv.is_departure = True
                movers.append(mv)
                controller.last_event = f"{vid} ({veh.duration_tier}) time up -> OUT"

        # 3. تحديث حركة السيارات المتحركة (دخول أو خروج)
        for mv in movers[:]:
            mv.update(dt)
            if mv.finished:
                vid = mv.vehicle_id
                if getattr(mv, "is_departure", False):
                    departing_ids.discard(vid)
                    finished_ids.add(vid)
                    view.remove_parked_vehicle(vid)
                    controller.depart_vehicle(vid)
                else:
                    slot_id = getattr(mv, "target_slot_id", "")
                    veh = controller.state.vehicles.get(vid)
                    tier_key = str(getattr(veh, "duration_tier", "SHORT")).upper()
                    duration = STAY_DURATIONS.get(tier_key, 8.0)
                    parked_timers[vid] = (sim_time, duration)
                    view.mark_vehicle_arrived(vid, slot_id, mv.vehicle_type, duration)
                movers.remove(mv)

        # 4. الرسم
        view.draw(state, sim_time)
        for mv in movers:
            mv.draw(screen)
        panel.draw(state, sim_time, controller.last_event)

        pygame.display.flip()

    pygame.quit()


def _spawn(controller, view, movers, finished_ids):
    tier = random.choices(
        list(TIER_WEIGHTS.keys()),
        weights=list(TIER_WEIGHTS.values()),
    )[0]
    result = controller.spawn_vehicle(duration_tier=tier)
    if result.get("success") and result.get("slot_id") is not None:
        vid = result["vehicle_id"]
        finished_ids.discard(vid)
        car_type = str(result["vehicle_type"]).upper()
        route = view.build_parking_route(result["slot_id"])
        mv = MovingVehicle(
            route,
            car_type,
            vid,
            speed=250.0,
            pixel_path=True,
        )
        mv.target_slot_id = result["slot_id"]
        mv.is_departure = False
        movers.append(mv)


if __name__ == "__main__":
    main()