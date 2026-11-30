"""
Central parking state for the Smart Parking Management System.

This is the single source of truth for slot occupancy, vehicle records,
and live statistics.  Only this module mutates occupancy; the AI module
reads state to allocate, and graphics reads state to render.  This
prevents conflicting updates (PROJECT_MASTER_GUIDE.md section 6).
"""

from typing import Dict, List, Optional
from src.common.constants import (
    VEHICLE_TYPES, DURATION_TIERS, TIER_CAPACITY, SLOTS_PER_SECTION,
    SHORT, MEDIUM, LONG, SHORT_MAX_SECONDS, MEDIUM_MAX_SECONDS,
)
from src.common.models import Vehicle, ParkingSlot


class ParkingState:
    """Owns all 30 slots and all active vehicles."""

    def __init__(self):
        self.slots: Dict[str, ParkingSlot] = {}
        self.vehicles: Dict[str, Vehicle] = {}
        self._init_slots()

    def _init_slots(self) -> None:
        """Create 30 slots: 10 per section with 3/4/3 tier split."""
        for section in VEHICLE_TYPES:
            for tier in DURATION_TIERS:
                for n in range(1, TIER_CAPACITY[tier] + 1):
                    slot_id = f"{section}-{tier}-{n:02d}"
                    self.slots[slot_id] = ParkingSlot(
                        slot_id=slot_id,
                        section=section,
                        configured_tier=tier,
                    )

    # ------------------------------------------------------------------
    # Queries
    # ------------------------------------------------------------------
    def get_slot(self, slot_id: str) -> Optional[ParkingSlot]:
        return self.slots.get(slot_id)

    def free_slots(self, section: Optional[str] = None,
                   tier: Optional[str] = None) -> List[ParkingSlot]:
        """Free slots, optionally filtered by section and/or tier."""
        return [s for s in self.slots.values()
                if s.is_free
                and (section is None or s.section == section)
                and (tier is None or s.configured_tier == tier)]

    def section_occupancy(self, section: str) -> int:
        return sum(1 for s in self.slots.values()
                   if s.section == section and s.occupied)

    def has_free_slot(self, section: str) -> bool:
        return any(s.is_free for s in self.slots.values()
                   if s.section == section)

    # ------------------------------------------------------------------
    # Vehicle lifecycle
    # ------------------------------------------------------------------
    def register_vehicle(self, vehicle: Vehicle) -> None:
        if vehicle.vehicle_id in self.vehicles:
            raise ValueError(f"Vehicle {vehicle.vehicle_id} already registered")
        self.vehicles[vehicle.vehicle_id] = vehicle

    def assign(self, vehicle_id: str, slot_id: str, overflow: bool = False) -> ParkingSlot:
        """Reserve the slot for the vehicle (marks occupied immediately)."""
        vehicle = self.vehicles.get(vehicle_id)
        if vehicle is None:
            raise ValueError(f"Unknown vehicle {vehicle_id}")
        if vehicle.assigned_slot_id is not None:
            raise RuntimeError(
                f"Vehicle {vehicle_id} is already assigned to "
                f"{vehicle.assigned_slot_id}")

        slot = self.slots.get(slot_id)
        if slot is None:
            raise ValueError(f"Unknown slot {slot_id}")
        if slot.occupied:
            raise RuntimeError(f"Slot {slot_id} is already occupied")

        slot.park(vehicle_id, overflow=overflow)
        vehicle.assigned_slot_id = slot_id
        vehicle.is_overflow = overflow
        return slot

    def depart(self, vehicle_id: str) -> Optional[str]:
        """A parked vehicle leaves; frees its slot and returns the slot_id."""
        vehicle = self.vehicles.get(vehicle_id)
        if vehicle is None:
            return None
        slot_id = vehicle.assigned_slot_id
        if slot_id is not None:
            slot = self.slots.get(slot_id)
            if slot is not None and slot.vehicle_id == vehicle_id:
                slot.release()
        del self.vehicles[vehicle_id]
        return slot_id

    # ------------------------------------------------------------------
    # Elapsed-time tier progression
    # ------------------------------------------------------------------
    def update_elapsed_tiers(self, current_time: float) -> List[str]:
        """
        Update each parked vehicle's elapsed_tier based on seconds parked.

        This changes only the vehicle's displayed tier — it never moves the
        vehicle and never modifies slot configured_tier or occupancy
        (PROJECT_MASTER_GUIDE.md section 2.3).
        """
        changed = []
        for vehicle in self.vehicles.values():
            if vehicle.assigned_slot_id is None:
                continue
            elapsed = current_time - vehicle.entry_time
            if elapsed > MEDIUM_MAX_SECONDS:
                new_tier = LONG
            elif elapsed > SHORT_MAX_SECONDS:
                new_tier = MEDIUM
            else:
                new_tier = SHORT
            if vehicle.elapsed_tier != new_tier:
                vehicle.elapsed_tier = new_tier
                changed.append(vehicle.vehicle_id)
        return changed

    # ------------------------------------------------------------------
    # Statistics
    # ------------------------------------------------------------------
    def stats(self) -> Dict:
        """Summary used by the graphics UI panel."""
        per_section = {}
        for section in VEHICLE_TYPES:
            slots = [s for s in self.slots.values() if s.section == section]
            per_section[section] = {
                "total": len(slots),
                "free": sum(1 for s in slots if s.is_free),
                "occupied": sum(1 for s in slots if s.occupied),
                "overflow": sum(1 for s in slots if s.is_overflow),
            }
        return {
            "total_slots": len(self.slots),
            "free": sum(1 for s in self.slots.values() if s.is_free),
            "occupied": sum(1 for s in self.slots.values() if s.occupied),
            "overflow": sum(1 for s in self.slots.values() if s.is_overflow),
            "active_vehicles": len(self.vehicles),
            "per_section": per_section,
        }

    def slot_tier_fill(self, slot_id: str) -> str:
        """
        Duration-tier to display for a slot's fill color.

        Occupied: the parked vehicle's elapsed tier.
        Free: the slot's configured tier.
        """
        slot = self.slots.get(slot_id)
        if slot is None:
            return SHORT
        if slot.occupied and slot.vehicle_id in self.vehicles:
            return self.vehicles[slot.vehicle_id].elapsed_tier
        return slot.configured_tier
