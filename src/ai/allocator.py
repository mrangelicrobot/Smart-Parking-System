"""
Parking space allocation module (AI component).

Implements the allocation sequence from PROJECT_MASTER_GUIDE.md section 4:
1. Find free slots in matching section + requested tier
2. Fall back within the same section to other tiers
3. Overflow to other sections if needed
4. Score and rank candidates
5. Return the assignment record

Public API:
  assign_parking(vehicle_type, duration_tier, state) -> dict
"""

from typing import List, Optional
from src.common.constants import (
    VEHICLE_TYPES, DURATION_TIERS, OVERFLOW_ORDER,
    SHORT, MEDIUM, LONG,
)
from src.common.models import ParkingSlot
from src.common.state import ParkingState


# Fallback tier search order within the same section
_TIER_FALLBACK = {
    SHORT:  [SHORT, MEDIUM, LONG],
    MEDIUM: [MEDIUM, SHORT, LONG],
    LONG:   [LONG, MEDIUM, SHORT],
}


def _score(slot: ParkingSlot, vehicle_type: str,
           duration_tier: str, is_overflow: bool) -> float:
    """
    Utility score for a candidate slot (higher = better).

    Criteria (hard constraints already enforced before scoring):
    - +10  : slot is in the vehicle's own section
    - +5   : slot's configured tier matches requested tier
    - -0.1 : per unit of slot number (prefer lower-numbered slots = closer to entrance)
    """
    score = 0.0
    if slot.section == vehicle_type:
        score += 10.0
    if slot.configured_tier == duration_tier:
        score += 5.0
    # slot_id ends with "-NN"; extract the number
    try:
        nn = int(slot.slot_id.rsplit("-", 1)[-1])
        score -= nn * 0.1
    except ValueError:
        pass
    return score


def assign_parking(vehicle_type: str,
                   duration_tier: str,
                   state: ParkingState) -> dict:
    """
    Select the best available slot for the vehicle.

    Args:
        vehicle_type  : one of SEDAN / SUV / SPORT
        duration_tier : one of SHORT / MEDIUM / LONG
        state         : current ParkingState (read-only here — caller must call
                        state.assign() to actually reserve the chosen slot)

    Returns:
        dict with keys:
          success          : bool
          slot_id          : str or None
          assigned_section : str or None
          requested_section: str
          is_overflow      : bool
          reason           : str (human-readable explanation)
    """
    if vehicle_type not in VEHICLE_TYPES:
        return _fail(vehicle_type, duration_tier,
                     f"Unknown vehicle_type '{vehicle_type}'")
    if duration_tier not in DURATION_TIERS:
        return _fail(vehicle_type, duration_tier,
                     f"Unknown duration_tier '{duration_tier}'")

    # --- 1. Try own section, preferred tier first, then fallback tiers ---
    for tier in _TIER_FALLBACK[duration_tier]:
        candidates = state.free_slots(section=vehicle_type, tier=tier)
        if candidates:
            best = max(candidates,
                       key=lambda s: _score(s, vehicle_type, duration_tier, False))
            reason = (f"Available {tier} slot in the {vehicle_type} section."
                      if tier == duration_tier
                      else f"No {duration_tier} slot available; "
                           f"assigned {tier} slot in {vehicle_type} section.")
            return _ok(best.slot_id, best.section, vehicle_type,
                       is_overflow=False, reason=reason)

    # --- 2. Overflow to other sections ---
    for other_section in OVERFLOW_ORDER.get(vehicle_type, []):
        for tier in _TIER_FALLBACK[duration_tier]:
            candidates = state.free_slots(section=other_section, tier=tier)
            if candidates:
                best = max(candidates,
                           key=lambda s: _score(s, vehicle_type, duration_tier, True))
                reason = (f"{vehicle_type} section full; overflow to "
                          f"{other_section} section ({tier} slot).")
                return _ok(best.slot_id, best.section, vehicle_type,
                           is_overflow=True, reason=reason)

    # --- 3. No space at all ---
    return _fail(vehicle_type, duration_tier,
                 "Parking lot is completely full.")


def _ok(slot_id: str, assigned_section: str, requested_section: str,
        is_overflow: bool, reason: str) -> dict:
    return {
        "success": True,
        "slot_id": slot_id,
        "assigned_section": assigned_section,
        "requested_section": requested_section,
        "is_overflow": is_overflow,
        "reason": reason,
    }


def _fail(requested_section: str, duration_tier: str, reason: str) -> dict:
    return {
        "success": False,
        "slot_id": None,
        "assigned_section": None,
        "requested_section": requested_section,
        "is_overflow": False,
        "reason": reason,
    }
