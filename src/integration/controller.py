"""
Central simulation controller — the single coordinator that glues
recognition, AI, and graphics together (PROJECT_MASTER_GUIDE.md section 6).

Responsibilities:
- owns the ParkingState (only place occupancy changes)
- spawns vehicles: image -> predict -> allocate -> route -> animate
- advances the simulation clock and updates elapsed tiers
- processes vehicle departures

It does not draw (graphics reads state) and does not classify
(recognition provides predictions).
"""

import random
import time as _time
from typing import Dict, List, Optional, Tuple

from src.common.constants import VEHICLE_TYPES, DURATION_TIERS, PREFERRED_SECTION
from src.common.models import Vehicle
from src.common.state import ParkingState
from src.ai.allocator import assign_parking
from src.ai.analytics import ParkingAnalytics
from src.ai.pathfinding import find_path
from src.graphics.layout import (
    SLOT_POSITIONS, ENTRANCE_CELL as GRID_ENTRANCE,
    EXIT_CELL as GRID_EXIT, access_cell,
)
from src.recognition.predictor import predict_vehicle


class SimulationController:
    """
    Drives the end-to-end demo flow:

        image -> Recognition.predict_vehicle()
              -> vehicle type + duration choice
              -> AI.assign_parking()
              -> AI.find_path()
              -> graphics animates the vehicle
              -> arrival marks the slot occupied
              -> statistics update
    """

    def __init__(self,
                 state: Optional[ParkingState] = None,
                 dataset_dir: str = "data/raw_dataset",
                 use_recognition: bool = True,
                 allocation_strategy: str = "baseline"):
        self.state = state or ParkingState()
        self.dataset_dir = dataset_dir
        self.use_recognition = use_recognition
        self.allocation_strategy = allocation_strategy
        self.clock = 0.0                     # simulation seconds
        self._vehicle_counter = 0
        self._vehicle_images = self._index_dataset()
        self.last_event: str = "System ready"
        self.decision_log: List[str] = []    # Phase 4.2
        self.last_prediction: Optional[Dict] = None # Phase 5.1
        self.analytics = ParkingAnalytics()
        self._last_sample_t = 0.0           # 1 Hz analytics sampling

    def push_decision(self, text: str):
        """Log a decision step for the AI Inspector."""
        self.decision_log.append(text)
        self.decision_log = self.decision_log[-10:]

    # ------------------------------------------------------------------
    # Dataset indexing (arrival images for the recognition step)
    # ------------------------------------------------------------------
    def _index_dataset(self) -> Dict[str, List[str]]:
        from pathlib import Path
        images = {}
        root = Path(self.dataset_dir)
        if not root.exists():
            return images
        for cls in VEHICLE_TYPES:
            paths = sorted((root / cls).glob(f"{cls}_*.png"))
            if paths:
                images[cls] = [str(p) for p in paths]
        return images

    # ------------------------------------------------------------------
    # Vehicle arrival
    # ------------------------------------------------------------------
    def spawn_vehicle(self,
                      true_type: Optional[str] = None,
                      duration_tier: Optional[str] = None) -> Dict:
        """
        Full arrival pipeline for one vehicle.

        Args:
            true_type      : ground-truth class if known (demo), else random
            duration_tier  : requested tier, else random

        Returns:
            dict describing the outcome (used by the demo UI/log).
        """
        self._vehicle_counter += 1
        vid = f"V{self._vehicle_counter:03d}"

        true_type = true_type or random.choice(VEHICLE_TYPES)
        duration_tier = duration_tier or random.choice(DURATION_TIERS)

        # 1. Recognition: pick an image of this class and classify it
        predicted = true_type
        parking_section = PREFERRED_SECTION.get(true_type, "SEDAN")
        confidence = 1.0
        probabilities = None
        if self.use_recognition:
            images = self._vehicle_images.get(true_type, [])
            if images:
                img_path = random.choice(images)
                result = predict_vehicle(img_path)
                if result.get("vehicle_type"):
                    predicted = result["vehicle_type"]
                    self.last_prediction = result # Store for Phase 5.1
                    parking_section = result.get("parking_section", predicted)
                    confidence = float(result.get("confidence", 1.0))
                    probabilities = result.get("probabilities")
                else:
                    self.last_event = f"{vid}: recognition failed, using fallback"
                    predicted = true_type
                    parking_section = PREFERRED_SECTION.get(predicted, "SEDAN")

        # 2. Register the vehicle (with recognition provenance)
        vehicle = Vehicle(vid, predicted, duration_tier, entry_time=self.clock)
        vehicle.true_type = true_type
        vehicle.recognition_confidence = confidence
        vehicle.recognition_probabilities = probabilities
        vehicle.car_variant = self._vehicle_counter  # stable per-vehicle look
        self.state.register_vehicle(vehicle)
        self.analytics.record_arrival(self.clock, vid, predicted, true_type)

        # 3. Allocate a slot
        demand = self.analytics.demand_pressure(self.clock)
        assignment = assign_parking(predicted, duration_tier, self.state,
                                    strategy=self.allocation_strategy,
                                    demand_pressure=demand,
                                    probabilities=probabilities)

        # Phase 4.2: Search / Decision Log
        if assignment["success"]:
            strat_label = "DEMAND" if self.allocation_strategy == "demand" else "BASELINE"
            msg = f"{vid}: {strat_label} select {assignment['slot_id']} ({assignment['reason']})"
            self.push_decision(msg)
        else:
            self.push_decision(f"{vid}: REJECTED — {assignment['reason']}")

        if not assignment["success"]:
            self.last_event = f"{vid}: rejected — lot full"
            self.state.depart(vid)  # vehicle leaves without parking
            return {"success": False, "vehicle_id": vid,
                    "reason": assignment["reason"]}

        slot_id = assignment["slot_id"]
        slot = self.state.get_slot(slot_id)

        # 4. Route: entrance -> access cell of the slot
        goal = access_cell(slot_id)
        path = find_path(GRID_ENTRANCE, goal, blocked_cells=set())

        if path is None:
            # Should not happen on this layout, but handle per contract
            self.last_event = f"{vid}: no route to {slot_id}"
            self.state.depart(vid)
            return {"success": False, "vehicle_id": vid,
                    "reason": "No route to assigned slot"}

        # 5. Reserve the slot (marks occupied at arrival; the animation
        #    is visual — per the agreed MVP the slot is reserved up-front
        #    so no other vehicle can take it mid-drive)
        self.state.assign(vid, slot_id, overflow=assignment["is_overflow"])

        # 6. Log + return the route for graphics to animate
        misclassified = (self.use_recognition and predicted != true_type)
        if misclassified:
            self.last_event = (f"{vid} MISPREDICTED as {predicted} "
                               f"(was {true_type}, {confidence:.0%}) -> {slot_id}")
        elif assignment["is_overflow"]:
            self.last_event = (f"{vid} ({predicted}/{duration_tier}) "
                               f"OVERFLOW -> {slot_id}")
        else:
            self.last_event = (f"{vid} ({predicted}/{duration_tier}) "
                               f"parked at {slot_id}")

        return {
            "success": True,
            "vehicle_id": vid,
            "vehicle_type": predicted,
            "true_type": true_type,
            "confidence": confidence,
            "duration_tier": duration_tier,
            "slot_id": slot_id,
            "is_overflow": assignment["is_overflow"],
            "reason": assignment["reason"],
            "path": path,
        }

    # ------------------------------------------------------------------
    # Clock / tier progression
    # ------------------------------------------------------------------
    def tick(self, dt: float) -> List[str]:
        """Advance the simulation clock; returns ids of tier-changed vehicles."""
        self.clock += dt
        # 1 Hz analytics sampling
        if self.clock - self._last_sample_t >= 1.0:
            self.analytics.sample(self.state, self.clock)
            self._last_sample_t = self.clock
        return self.state.update_elapsed_tiers(self.clock)

    # ------------------------------------------------------------------
    # Departures
    # ------------------------------------------------------------------
    def depart_vehicle(self, vehicle_id: str) -> Optional[str]:
        vehicle = self.state.vehicles.get(vehicle_id)
        duration = (self.clock - vehicle.entry_time) if vehicle else 0.0
        slot_id = self.state.depart(vehicle_id)
        if slot_id:
            self.analytics.record_departure(self.clock, vehicle_id, duration)
            self.last_event = f"{vehicle_id} departed from {slot_id}"
        return slot_id

    def auto_departures(self, max_parked_seconds: float = 35.0) -> List[str]:
        """
        Automatically remove vehicles parked longer than the threshold.
        Keeps the demo self-sustaining.
        """
        departed = []
        for vid in list(self.state.vehicles.keys()):
            v = self.state.vehicles[vid]
            if v.assigned_slot_id and (self.clock - v.entry_time) > max_parked_seconds:
                self.depart_vehicle(vid)
                departed.append(vid)
        return departed
