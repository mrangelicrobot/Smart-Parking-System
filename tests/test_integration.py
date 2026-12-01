"""
Integration tests for the full end-to-end simulation pipeline.
Run:  pytest tests/test_integration.py -v
"""

import os
os.environ["SDL_VIDEODRIVER"] = "dummy"

import random
import pytest
import pygame

from src.common.constants import (
    VEHICLE_TYPES, DURATION_TIERS, SEDAN, SUV, SPORT, SHORT, MEDIUM, LONG,
    WINDOW_WIDTH, WINDOW_HEIGHT,
)
from src.common.state import ParkingState
from src.integration.controller import SimulationController
from src.graphics.parking_view import ParkingView
from src.graphics.ui import UIPanel
from src.graphics.animation import MovingVehicle


@pytest.fixture(scope="module")
def pygame_screen():
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    yield screen
    pygame.quit()


@pytest.fixture
def fresh_controller():
    state = ParkingState()
    return SimulationController(state, use_recognition=True)


# ---------------------------------------------------------------------------
# Full pipeline: image → recognition → allocation → route
# ---------------------------------------------------------------------------
class TestFullPipeline:

    def test_spawn_returns_success(self, fresh_controller):
        result = fresh_controller.spawn_vehicle(
            true_type=SEDAN, duration_tier=SHORT)
        assert result["success"]
        assert result["vehicle_type"] in VEHICLE_TYPES
        assert result["slot_id"] is not None
        assert result["path"] is not None
        assert len(result["path"]) >= 1

    def test_spawn_all_types(self, fresh_controller):
        for vtype in VEHICLE_TYPES:
            for tier in DURATION_TIERS:
                r = fresh_controller.spawn_vehicle(
                    true_type=vtype, duration_tier=tier)
                assert r["success"], (
                    f"spawn failed for {vtype}/{tier}: {r['reason']}")

    def test_slot_becomes_occupied(self, fresh_controller):
        r = fresh_controller.spawn_vehicle(
            true_type=SUV, duration_tier=MEDIUM)
        slot = fresh_controller.state.get_slot(r["slot_id"])
        assert slot.occupied
        assert slot.vehicle_id == r["vehicle_id"]

    def test_vehicle_cannot_take_two_slots(self, fresh_controller):
        r = fresh_controller.spawn_vehicle(
            true_type=SEDAN, duration_tier=SHORT)
        vid = r["vehicle_id"]
        with pytest.raises(RuntimeError):
            fresh_controller.state.assign(vid, f"{SUV}-{SHORT}-01")

    def test_path_starts_at_entrance(self):
        from src.graphics.layout import ENTRANCE_CELL
        state = ParkingState()
        ctrl = SimulationController(state)
        r = ctrl.spawn_vehicle(true_type=SPORT, duration_tier=SHORT)
        assert r["path"][0] == ENTRANCE_CELL

    def test_path_ends_near_slot(self):
        from src.graphics.layout import access_cell
        state = ParkingState()
        ctrl = SimulationController(state)
        r = ctrl.spawn_vehicle(true_type=SEDAN, duration_tier=MEDIUM)
        assert r["path"][-1] == access_cell(r["slot_id"])

    def test_lot_full_returns_failure(self):
        state = ParkingState()
        ctrl = SimulationController(state, use_recognition=False)
        successes = 0
        for _ in range(35):   # more than 30 slots
            r = ctrl.spawn_vehicle()
            if r["success"]:
                successes += 1
        assert successes == 30, f"Expected 30, got {successes}"
        # Next one must fail
        r = ctrl.spawn_vehicle()
        assert not r["success"]

    def test_overflow_triggers_when_section_full(self):
        state = ParkingState()
        ctrl = SimulationController(state, use_recognition=False)
        # Fill the entire SEDAN section (10 slots)
        for _ in range(10):
            ctrl.spawn_vehicle(true_type=SEDAN, duration_tier=SHORT)
        r = ctrl.spawn_vehicle(true_type=SEDAN, duration_tier=SHORT)
        assert r["success"]
        assert r["is_overflow"]
        assert r["slot_id"].startswith(("SUV-", "SPORT-"))

    def test_departure_frees_slot(self):
        state = ParkingState()
        ctrl = SimulationController(state)
        r = ctrl.spawn_vehicle(true_type=SPORT, duration_tier=LONG)
        vid = r["vehicle_id"]
        slot_id = r["slot_id"]
        ctrl.depart_vehicle(vid)
        assert state.get_slot(slot_id).is_free
        assert vid not in state.vehicles


# ---------------------------------------------------------------------------
# Clock and tier progression
# ---------------------------------------------------------------------------
class TestClockAndTiers:

    def test_elapsed_tier_changes_at_10s(self):
        state = ParkingState()
        ctrl = SimulationController(state)
        r = ctrl.spawn_vehicle(true_type=SEDAN, duration_tier=SHORT)
        vid = r["vehicle_id"]
        assert state.vehicles[vid].elapsed_tier == SHORT
        ctrl.tick(11.0)
        assert state.vehicles[vid].elapsed_tier == MEDIUM

    def test_elapsed_tier_reaches_long(self):
        state = ParkingState()
        ctrl = SimulationController(state)
        r = ctrl.spawn_vehicle(true_type=SUV, duration_tier=SHORT)
        vid = r["vehicle_id"]
        ctrl.tick(21.0)
        assert state.vehicles[vid].elapsed_tier == LONG

    def test_slot_configured_tier_unchanged(self):
        """Elapsed tier changes must not overwrite the slot's configured tier."""
        state = ParkingState()
        ctrl = SimulationController(state)
        r = ctrl.spawn_vehicle(true_type=SEDAN, duration_tier=SHORT)
        slot = state.get_slot(r["slot_id"])
        original_tier = slot.configured_tier
        ctrl.tick(25.0)
        assert slot.configured_tier == original_tier

    def test_auto_departures(self):
        state = ParkingState()
        ctrl = SimulationController(state)
        for _ in range(5):
            ctrl.spawn_vehicle()
        ctrl.tick(36.0)  # past the 35s threshold
        departed = ctrl.auto_departures(max_parked_seconds=35.0)
        assert len(departed) == 5
        assert len(state.vehicles) == 0

    def test_stats_match_state(self):
        state = ParkingState()
        ctrl = SimulationController(state)
        for _ in range(7):
            ctrl.spawn_vehicle()
        s = state.stats()
        assert s["occupied"] == 7
        assert s["free"] == 23
        assert s["total_slots"] == 30


# ---------------------------------------------------------------------------
# Graphics rendering (headless)
# ---------------------------------------------------------------------------
class TestGraphicsHeadless:

    def test_parking_view_draw(self, pygame_screen):
        state = ParkingState()
        ctrl = SimulationController(state)
        for _ in range(5):
            ctrl.spawn_vehicle()
        view = ParkingView(pygame_screen)
        view.draw(state, 0.0)   # must not raise

    def test_ui_panel_draw(self, pygame_screen):
        state = ParkingState()
        ctrl = SimulationController(state)
        ctrl.spawn_vehicle(true_type=SEDAN, duration_tier=SHORT)
        panel = UIPanel(pygame_screen)
        panel.draw(state, 5.0, "Test event")

    def test_animation_moves(self):
        from src.graphics.layout import ENTRANCE_CELL
        state = ParkingState()
        ctrl = SimulationController(state)
        r = ctrl.spawn_vehicle(true_type=SPORT, duration_tier=SHORT)
        mv = MovingVehicle(r["path"], r["vehicle_type"], r["vehicle_id"])
        assert not mv.finished
        for _ in range(300):
            mv.update(1/60)
        assert mv.finished

    def test_animation_all_types(self):
        for vtype in VEHICLE_TYPES:
            state = ParkingState()
            ctrl = SimulationController(state)
            r = ctrl.spawn_vehicle(true_type=vtype, duration_tier=SHORT)
            mv = MovingVehicle(r["path"], r["vehicle_type"], r["vehicle_id"])
            for _ in range(500):
                mv.update(1/60)
            assert mv.finished


# ---------------------------------------------------------------------------
# Acceptance checklist from PROJECT_MASTER_GUIDE.md section 11
# ---------------------------------------------------------------------------
class TestAcceptanceChecklist:

    def test_exactly_30_unique_spaces(self):
        state = ParkingState()
        ids = list(state.slots.keys())
        assert len(ids) == 30
        assert len(set(ids)) == 30

    def test_each_section_10_spaces(self):
        state = ParkingState()
        for section in VEHICLE_TYPES:
            count = sum(1 for s in state.slots.values()
                        if s.section == section)
            assert count == 10

    def test_occupied_slot_not_allocatable(self):
        state = ParkingState()
        ctrl = SimulationController(state)
        r = ctrl.spawn_vehicle(true_type=SEDAN, duration_tier=SHORT)
        slot_id = r["slot_id"]
        # Try to assign a second vehicle to the same slot
        with pytest.raises(RuntimeError):
            state.register_vehicle(
                from_src := __import__("src.common.models",
                                       fromlist=["Vehicle"]).Vehicle(
                    "V999", SEDAN, SHORT))
            state.assign("V999", slot_id)

    def test_overflow_preserves_original_category(self):
        state = ParkingState()
        ctrl = SimulationController(state, use_recognition=False)
        for _ in range(10):
            ctrl.spawn_vehicle(true_type=SEDAN, duration_tier=SHORT)
        r = ctrl.spawn_vehicle(true_type=SEDAN, duration_tier=SHORT)
        assert r["success"]
        assert r["is_overflow"]
        vehicle = state.vehicles[r["vehicle_id"]]
        assert vehicle.vehicle_type == SEDAN   # type preserved even in overflow

    def test_exit_frees_correct_slot(self):
        state = ParkingState()
        ctrl = SimulationController(state)
        r = ctrl.spawn_vehicle(true_type=SPORT, duration_tier=MEDIUM)
        vid, slot_id = r["vehicle_id"], r["slot_id"]
        ctrl.depart_vehicle(vid)
        assert state.get_slot(slot_id).is_free
        assert state.get_slot(slot_id).vehicle_id is None

    def test_recognition_returns_valid_type(self):
        from src.recognition.predictor import predict_vehicle
        from pathlib import Path
        for cls in VEHICLE_TYPES:
            cls_dir = Path("data/raw_dataset") / cls
            path = sorted(cls_dir.glob(f"{cls}_*.png"))[0]
            result = predict_vehicle(path)
            assert result["vehicle_type"] in VEHICLE_TYPES

    def test_a_star_returns_valid_path(self):
        from src.ai.pathfinding import find_path
        from src.graphics.layout import ENTRANCE_CELL, access_cell, SLOT_POSITIONS
        state = ParkingState()
        slot_id = f"{SEDAN}-{SHORT}-01"
        goal = access_cell(slot_id)
        path = find_path(ENTRANCE_CELL, goal, blocked_cells=set())
        assert path is not None
        assert path[0] == ENTRANCE_CELL
        assert path[-1] == goal
        # consecutive cells are adjacent (manhattan dist == 1)
        for a, b in zip(path, path[1:]):
            dist = abs(a[0] - b[0]) + abs(a[1] - b[1])
            assert dist == 1
