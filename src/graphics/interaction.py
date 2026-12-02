"""
Mouse interaction for the parking lot (G3).

Handles hover tooltips and slot pinning, all in world coordinates via
the camera inverse transform, so they stay correct under pan/zoom.

Public API:
  InteractionManager(camera, view, state)
  im.update_hover(mouse_xy, current_time) -> hover info dict or None
  im.click(mouse_xy) -> bool (True if the click was consumed)
  im.pinned_info(current_time) -> pinned slot info dict or None
"""

from typing import Optional, Tuple

from src.common.constants import VEHICLE_TYPES
from src.graphics.layout import SLOT_POSITIONS, CELL_SIZE


class InteractionManager:
    """Hover/click handling over slots and parked cars."""

    def __init__(self, camera, view, state):
        self.camera = camera
        self.view = view
        self.state = state
        self.pinned_slot: Optional[str] = None

    # ------------------------------------------------------------------
    def _slot_at_screen(self, mouse_xy) -> Optional[str]:
        """Screen point -> slot_id under it, or None."""
        wx, wy = self.camera.unapply(mouse_xy)
        col, row = int(wx // CELL_SIZE), int(wy // CELL_SIZE)
        for slot_id, (c, r) in SLOT_POSITIONS.items():
            if (c, r) == (col, row):
                return slot_id
        return None

    # ------------------------------------------------------------------
    def update_hover(self, mouse_xy, current_time: float):
        """
        Return a tooltip info dict for whatever is under the mouse,
        or None. The UI renders the actual tooltip box.
        """
        slot_id = self._slot_at_screen(mouse_xy)
        if not slot_id:
            return None
        slot = self.state.get_slot(slot_id)
        if slot is None:
            return None

        info = {
            "kind": "slot",
            "slot_id": slot_id,
            "section": slot.section,
            "configured_tier": slot.configured_tier,
            "occupied": slot.occupied,
            "is_overflow": slot.is_overflow,
        }

        if slot.occupied and slot.vehicle_id in self.state.vehicles:
            v = self.state.vehicles[slot.vehicle_id]
            info.update({
                "vehicle_id": v.vehicle_id,
                "vehicle_type": v.vehicle_type,
                "true_type": getattr(v, "true_type", None),
                "confidence": getattr(v, "recognition_confidence", 1.0),
                "elapsed": max(0.0, current_time - v.entry_time),
                "elapsed_tier": v.elapsed_tier,
                "duration_tier": v.duration_tier,
            })
        return info

    # ------------------------------------------------------------------
    def click(self, mouse_xy) -> bool:
        """
        Left-click: pin/unpin a slot. Returns True if the click hit a
        slot (so the caller knows not to start a camera drag).
        """
        slot_id = self._slot_at_screen(mouse_xy)
        if slot_id:
            self.pinned_slot = (None if self.pinned_slot == slot_id
                                else slot_id)
            return True
        self.pinned_slot = None
        return False

    # ------------------------------------------------------------------
    def pinned_info(self, current_time: float):
        """Info dict for the pinned slot (same shape as hover info)."""
        if not self.pinned_slot:
            return None
        saved = self.pinned_slot
        # Reuse hover computation by faking the mouse over the slot cell
        col, row = SLOT_POSITIONS[saved]
        wx = col * CELL_SIZE + CELL_SIZE / 2
        wy = row * CELL_SIZE + CELL_SIZE / 2
        # world -> screen: (w - cam) * zoom
        sx = (wx - self.camera.x) * self.camera.zoom
        sy = (wy - self.camera.y) * self.camera.zoom
        return self.update_hover((sx, sy), current_time)
