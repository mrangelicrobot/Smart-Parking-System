"""
Camera — pan/zoom transform between world (lot) and screen coordinates.

All rendering goes world -> screen via Camera.apply(); all mouse
hit-testing goes screen -> world via Camera.unapply(). The camera
keeps the view clamped to the lot bounds (plus a small margin) and
supports smooth zoom toward the mouse position.

Public API:
  Camera(view_width, view_height, world_size)
  camera.apply(pt) / apply_rect(rect)
  camera.unapply(pt)
  camera.zoom_at(mouse_xy, factor)
  camera.pan(dx, dy)
  camera.reset()
"""

import math
from typing import List, Tuple

RectLike = Tuple[int, int, int, int]


class Camera:
    """2D pan/zoom camera over the parking-lot world."""

    MIN_ZOOM = 0.5
    MAX_ZOOM = 3.0

    def __init__(self, view_width: int, view_height: int,
                 world_width: int, world_height: int):
        self.view_width = view_width
        self.view_height = view_height
        self.world_width = world_width
        self.world_height = world_height
        # Zoom 1.0 shows the whole lot exactly like the pre-camera code.
        self.zoom = 1.0
        # Top-left of the camera in world coordinates (floats).
        self.x = 0.0
        self.y = 0.0
        self._clamp()

    # ------------------------------------------------------------------
    # Transforms
    # ------------------------------------------------------------------
    def apply(self, pt: Tuple[float, float]) -> Tuple[int, int]:
        """World point -> screen point."""
        return (int(round((pt[0] - self.x) * self.zoom)),
                int(round((pt[1] - self.y) * self.zoom)))

    def apply_rect(self, rect: RectLike) -> RectLike:
        """World rect (x, y, w, h) -> screen rect."""
        sx, sy = self.apply((rect[0], rect[1]))
        return (sx, sy,
                int(round(rect[2] * self.zoom)),
                int(round(rect[3] * self.zoom)))

    def unapply(self, pt: Tuple[float, float]) -> Tuple[float, float]:
        """Screen point -> world point (for mouse hit-testing)."""
        return ((pt[0] / self.zoom) + self.x,
                (pt[1] / self.zoom) + self.y)

    def scale(self, length: float) -> float:
        """Scale a world length (line width, font size) to screen."""
        return length * self.zoom

    # ------------------------------------------------------------------
    # Controls
    # ------------------------------------------------------------------
    def zoom_at(self, screen_xy: Tuple[int, int], factor: float) -> None:
        """Zoom by `factor` keeping the world point under the cursor fixed."""
        wx, wy = self.unapply(screen_xy)
        new_zoom = max(self.MIN_ZOOM, min(self.MAX_ZOOM, self.zoom * factor))
        if new_zoom == self.zoom:
            return
        self.zoom = new_zoom
        # Keep (wx, wy) mapped to the same screen point:
        #   screen = (w - cam.x) * zoom
        # => cam.x = wx - screen_x / zoom
        self.x = wx - screen_xy[0] / self.zoom
        self.y = wy - screen_xy[1] / self.zoom
        self._clamp()

    def pan(self, dx: int, dy: int) -> None:
        """Pan by screen-pixel deltas (drag or arrow keys)."""
        self.x += dx / self.zoom
        self.y += dy / self.zoom
        self._clamp()

    def reset(self) -> None:
        """Back to the default whole-lot view."""
        self.zoom = 1.0
        self.x = 0.0
        self.y = 0.0
        self._clamp()

    # ------------------------------------------------------------------
    # Clamping
    # ------------------------------------------------------------------
    def _clamp(self) -> None:
        """
        Keep the camera inside the world. When zoomed out past fitting,
        center the world; otherwise keep edges attached to view edges.
        """
        # Visible world size
        vw = self.view_width / self.zoom
        vh = self.view_height / self.zoom

        if vw >= self.world_width:
            # Center horizontally
            self.x = (self.world_width - vw) / 2.0
        else:
            self.x = max(0.0, min(self.x, self.world_width - vw))

        if vh >= self.world_height:
            self.y = (self.world_height - vh) / 2.0
        else:
            self.y = max(0.0, min(self.y, self.world_height - vh))
