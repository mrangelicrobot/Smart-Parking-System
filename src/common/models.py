"""
Shared data models for the Smart Parking Management System.

Defines the canonical vehicle and slot record structures agreed in
PROJECT_MASTER_GUIDE.md section 6.  All modules must use these
dataclasses — never create ad-hoc dicts with the same keys.
"""

from dataclasses import dataclass, field
from typing import Optional, Tuple
from src.common.constants import DURATION_TIERS, VEHICLE_TYPES


@dataclass
class Vehicle:
    """
    Represents a vehicle in the simulation.

    vehicle_id      : unique string, e.g. "V001"
    vehicle_type    : one of SEDAN / SUV / SPORT
    duration_tier   : requested tier SHORT / MEDIUM / LONG
    entry_time      : simulation clock time when the vehicle arrived (seconds)
    assigned_slot_id: slot_id of the assigned space, or None if not yet parked
    elapsed_tier    : current elapsed-time tier (may differ from duration_tier
                      as time passes); separate from the slot's configured_tier
    is_overflow     : True if parked outside the vehicle's preferred section
    """
    vehicle_id: str
    vehicle_type: str
    duration_tier: str
    entry_time: float = 0.0
    assigned_slot_id: Optional[str] = None
    elapsed_tier: str = field(init=False)
    is_overflow: bool = False
    # Phase 3: recognition provenance (A4) — what the classifier saw/said
    true_type: Optional[str] = None          # ground-truth class (demo knows it)
    recognition_confidence: float = 1.0      # classifier confidence in predicted type
    recognition_probabilities: Optional[dict] = None  # per-class probabilities
    car_variant: int = 0                     # which of the 8-type designs to render

    def __post_init__(self):
        if self.vehicle_type not in VEHICLE_TYPES:
            raise ValueError(f"Invalid vehicle_type '{self.vehicle_type}'. "
                             f"Must be one of {VEHICLE_TYPES}")
        if self.duration_tier not in DURATION_TIERS:
            raise ValueError(f"Invalid duration_tier '{self.duration_tier}'. "
                             f"Must be one of {DURATION_TIERS}")
        self.elapsed_tier = self.duration_tier


@dataclass
class ParkingSlot:
    """
    Represents one parking space.

    slot_id        : unique ID, format "{SECTION}-{TIER}-{NN}", e.g. "SEDAN-SHORT-01"
    section        : SEDAN / SUV / SPORT
    configured_tier: SHORT / MEDIUM / LONG
    occupied       : True if a vehicle is currently parked here
    vehicle_id     : id of the parked vehicle, or None when free
    is_overflow    : True if the slot is currently used as an overflow space
    position       : (col, row) grid coordinates for pathfinding / drawing
    """
    slot_id: str
    section: str
    configured_tier: str
    occupied: bool = False
    vehicle_id: Optional[str] = None
    is_overflow: bool = False
    position: Tuple[int, int] = (0, 0)

    def __post_init__(self):
        if self.section not in VEHICLE_TYPES:
            raise ValueError(f"Invalid section '{self.section}'")
        if self.configured_tier not in DURATION_TIERS:
            raise ValueError(f"Invalid configured_tier '{self.configured_tier}'")

    @property
    def is_free(self) -> bool:
        return not self.occupied

    def park(self, vehicle_id: str, overflow: bool = False) -> None:
        """Mark this slot as occupied by the given vehicle."""
        if self.occupied:
            raise RuntimeError(
                f"Slot {self.slot_id} is already occupied by {self.vehicle_id}")
        self.occupied = True
        self.vehicle_id = vehicle_id
        self.is_overflow = overflow

    def release(self) -> None:
        """Mark this slot as free."""
        self.occupied = False
        self.vehicle_id = None
        self.is_overflow = False
