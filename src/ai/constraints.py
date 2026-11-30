"""
Constraint checking for the allocation module (CSP component).

Separates hard constraints (must hold) from preferences (soft scoring).
The allocator calls these checks before scoring any candidate slot.
"""

from typing import List
from src.common.models import ParkingSlot
from src.common.state import ParkingState
from src.common.constants import VEHICLE_TYPES, OVERFLOW_ORDER


def slot_is_free(slot: ParkingSlot) -> bool:
    """Hard constraint: a slot must be free to be allocated."""
    return slot.is_free


def slot_is_reachable(slot: ParkingSlot,
                       blocked_cells: set = None) -> bool:
    """Hard constraint: the slot must be reachable on the road grid.

    A slot is reachable when its access cell is not blocked.  (The full
    route check is done by pathfinding; this is the cheap pre-check.)
    """
    if blocked_cells is None:
        return True
    access = getattr(slot, "access_cell", None)
    return access not in blocked_cells


def section_allowed(slot: ParkingSlot, vehicle_type: str,
                    overflow_enabled: bool) -> bool:
    """Hard constraint: category restriction, unless overflow is enabled."""
    if slot.section == vehicle_type:
        return True
    if not overflow_enabled:
        return False
    return slot.section in OVERFLOW_ORDER.get(vehicle_type, [])


def eligible_slots(state: ParkingState,
                   vehicle_type: str,
                   overflow_enabled: bool = True,
                   blocked_cells: set = None) -> List[ParkingSlot]:
    """Return all slots passing every hard constraint."""
    if vehicle_type not in VEHICLE_TYPES:
        return []
    return [s for s in state.free_slots()
            if slot_is_reachable(s, blocked_cells)
            and section_allowed(s, vehicle_type, overflow_enabled)]
