"""
Utility scoring for candidate parking slots.

This is a transparent weighted-rule utility function, NOT a trained
machine-learning model (see PROJECT_MASTER_GUIDE.md section 4).
The weights below are the documented, agreed-upon defaults.
"""

from src.common.models import ParkingSlot

WEIGHTS = {
    "own_section": 10.0,      # slot in the vehicle's own section
    "tier_match": 5.0,        # configured tier == requested tier
    "slot_number": -0.1,      # prefer lower-numbered (nearer entrance) slots
    "overflow_penalty": -3.0, # mild penalty for parking in another section
}


def score_slot(slot: ParkingSlot,
               vehicle_type: str,
               duration_tier: str) -> float:
    """
    Utility score for a candidate slot (higher is better).

    Hard constraints (free, reachable, category) must already be enforced
    by src/ai/constraints.py before calling this.
    """
    score = 0.0
    if slot.section == vehicle_type:
        score += WEIGHTS["own_section"]
    else:
        score += WEIGHTS["overflow_penalty"]
    if slot.configured_tier == duration_tier:
        score += WEIGHTS["tier_match"]
    try:
        nn = int(slot.slot_id.rsplit("-", 1)[-1])
        score += WEIGHTS["slot_number"] * nn
    except ValueError:
        pass
    return score


def best_slot(candidates, vehicle_type: str, duration_tier: str) -> "ParkingSlot | None":
    """Pick the highest-scoring candidate, or None for an empty list."""
    if not candidates:
        return None
    return max(candidates,
               key=lambda s: score_slot(s, vehicle_type, duration_tier))
