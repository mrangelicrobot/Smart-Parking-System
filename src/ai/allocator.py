"""
Parking space allocation module (AI component).

Implements the allocation sequence from PROJECT_MASTER_GUIDE.md section 4:
1. Find free slots in matching section + requested tier
2. Fall back within the same section to other tiers
3. Overflow to other sections if needed
4. Score and rank candidates (including classifier probabilities if provided)
5. Return the assignment record

Public API:
  assign_parking(vehicle_type, duration_tier, state, probabilities=None) -> dict
"""

from typing import Dict, Optional
from src.common.constants import (
    BASE_VEHICLE_TYPES, VEHICLE_TYPES, DURATION_TIERS, OVERFLOW_ORDER,
    SEDAN, SHORT, MEDIUM, LONG,
)
from src.common.models import ParkingSlot
from src.common.state import ParkingState


# Fallback tier search order within the same section
_TIER_FALLBACK = {
    SHORT:  [SHORT, MEDIUM, LONG],
    MEDIUM: [MEDIUM, SHORT, LONG],
    LONG:   [LONG, MEDIUM, SHORT],
}


def _score(slot: ParkingSlot, target_section: str,
          duration_tier: str, probabilities: Optional[Dict[str, float]] = None) -> float:
    """
    Utility score for a candidate slot (higher = better).

    Criteria:
    - +10.0 : slot is in the target section
    - +5.0  : slot's configured tier matches requested tier
    - +up to 4.0 : classifier similarity probability for slot.section
    - -0.1  : per unit of slot number (prefer lower-numbered slots = closer to entrance)
    """
    score = 0.0
    if slot.section == target_section:
        score += 10.0
    if slot.configured_tier == duration_tier:
        score += 5.0
    if probabilities:
        score += float(probabilities.get(slot.section, 0.0)) * 4.0
    # slot_id ends with "-NN"; extract the number
    try:
        nn = int(slot.slot_id.rsplit("-", 1)[-1])
        score -= nn * 0.1
    except ValueError:
        pass
    return score


def assign_parking(vehicle_type: str,
                   duration_tier: str,
                   state: ParkingState,
                   probabilities: Optional[Dict[str, float]] = None,
                   strategy: str = "baseline",
                   demand_pressure: Optional[dict] = None) -> dict:
    """
    Select the best available slot for the vehicle.

    Args:
        vehicle_type  : target section or vehicle category
        duration_tier : one of SHORT / MEDIUM / LONG
        state         : current ParkingState (read-only here)
        probabilities : optional dict of class probabilities from the classifier,
                        e.g. {"SEDAN": 0.2, "SUV": 0.6, "SPORT": 0.2}

    Returns:
        dict with keys:
          success, slot_id, assigned_section, requested_section,
          is_overflow, reason
    """
    if duration_tier not in DURATION_TIERS:
        return _fail(vehicle_type, duration_tier,
                     f"Unknown duration_tier '{duration_tier}'")
    if strategy not in ("baseline", "demand"):
        return _fail(vehicle_type, duration_tier,
                     f"Unknown strategy '{strategy}'")

    # Resolve the physical parking section: if the caller passed a base
    # section name it is used directly; if they passed a hybrid vehicle
    # category (or a category not in the base list), map via PREFERRED_SECTION.
    from src.common.constants import PREFERRED_SECTION
    target_section = (vehicle_type
                      if vehicle_type in BASE_VEHICLE_TYPES
                      else PREFERRED_SECTION.get(vehicle_type, SEDAN))

    # --- 1. Try target section, preferred tier first, then fallback tiers ---
    for tier in _TIER_FALLBACK[duration_tier]:
        candidates = state.free_slots(section=target_section, tier=tier)
        if candidates:
            best = max(
                candidates,
                key=lambda s: _score(s, target_section, duration_tier, probabilities),
            )
            reason = (f"Target {tier} match"
                      if tier == duration_tier
                      else f"Section match, tier fallback {tier}")
            return _ok(best.slot_id, best.section, vehicle_type,
                       is_overflow=False, reason=reason)

    # --- 2. Overflow to other sections (ranked by similarity probability if available) ---
    other_sections = list(OVERFLOW_ORDER.get(target_section, []))
    if probabilities:
        other_sections.sort(
            key=lambda sec: float(probabilities.get(sec, 0.0)),
            reverse=True,
        )

    for other_section in other_sections:
        for tier in _TIER_FALLBACK[duration_tier]:
            candidates = state.free_slots(section=other_section, tier=tier)
            if candidates:
                best = max(
                    candidates,
                    key=lambda s: _score(s, target_section, duration_tier, probabilities),
                )
                reason = (f"Overflow to {other_section} ({tier})")
                if strategy == "demand" and demand_pressure:
                    # Academic flourish for the AI instructor (Phase 4.3)
                    pressure = demand_pressure.get(target_section, 0.0)
                    reason = f"Demand {pressure:.1f} triggers overflow -> {other_section}"

                return _ok(best.slot_id, best.section, vehicle_type,
                           is_overflow=True, reason=reason)

    # --- 3. No space at all ---
    return _fail(target_section, duration_tier,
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
