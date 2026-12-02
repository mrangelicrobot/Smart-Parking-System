"""
Parking analytics (A5) — rolling metrics computed from the simulation.

Keeps ring buffers of recent events and periodic samples so the UI can
render live numbers and sparklines:

  arrivals/min (per class and total), occupancy %, overflow rate,
  average park duration, misclassification rate.

Public API:
  ParkingAnalytics()
  a.record_arrival(vehicle_id, predicted, true_type)
  a.record_departure(vehicle_id, duration_seconds)
  a.sample(state, current_time)      # call ~1x/second
  a.metrics() -> dict                # latest values
  a.series(name) -> list             # ring buffer for sparklines
"""

import time
from collections import deque
from typing import Dict, List, Optional

from src.common.constants import VEHICLE_TYPES

WINDOW_SECONDS = 60.0        # rolling window for rate metrics
SAMPLE_CAPACITY = 120        # ~2 minutes of 1 Hz samples
ARRIVALS_TAU = 15.0          # exp-decay half-life-ish for demand (A1)


class ParkingAnalytics:
    """Rolling statistics over the live simulation."""

    def __init__(self):
        # Event logs (time-ordered; timestamps are sim-clock seconds)
        self._arrivals = deque()        # (t, vehicle_id, predicted, true_type)
        self._departures = deque()       # (t, vehicle_id, duration_s)
        self._samples = deque(maxlen=SAMPLE_CAPACITY)  # (t, metrics-dict)
        self._now = 0.0

    # ------------------------------------------------------------------
    # Recording
    # ------------------------------------------------------------------
    def record_arrival(self, current_time: float, vehicle_id: str,
                       predicted: str, true_type: Optional[str]) -> None:
        self._now = max(self._now, current_time)
        self._arrivals.append((current_time, vehicle_id, predicted, true_type))

    def record_departure(self, current_time: float, vehicle_id: str,
                         duration_s: float) -> None:
        self._now = max(self._now, current_time)
        self._departures.append((current_time, vehicle_id, duration_s))

    # ------------------------------------------------------------------
    # Periodic sampling (call ~1x per sim second)
    # ------------------------------------------------------------------
    def sample(self, state, current_time: float) -> Dict:
        """Prune old events, snapshot current metrics, store the sample."""
        self._now = current_time
        self._prune(current_time)

        total = len(state.slots)
        occupied = sum(1 for s in state.slots.values() if s.occupied)
        overflow = sum(1 for s in state.slots.values() if s.is_overflow)

        arr_window = [a for a in self._arrivals
                      if current_time - a[0] <= WINDOW_SECONDS]
        mis = [a for a in arr_window if a[3] is not None and a[2] != a[3]]

        dep_window = [d for d in self._departures
                      if current_time - d[0] <= WINDOW_SECONDS]

        m = {
            "time": current_time,
            "occupancy_pct": 100.0 * occupied / total if total else 0.0,
            "overflow_count": overflow,
            "active_vehicles": len(state.vehicles),
            "arrivals_per_min": 60.0 * len(arr_window) / WINDOW_SECONDS,
            "departures_per_min": 60.0 * len(dep_window) / WINDOW_SECONDS,
            "avg_park_duration": (sum(d[2] for d in dep_window) / len(dep_window)
                                 if dep_window else 0.0),
            "overflow_rate": (100.0 * overflow / occupied) if occupied else 0.0,
            "misclassification_rate": (100.0 * len(mis) / len(arr_window)
                                       if arr_window else 0.0),
            "arrivals_by_class": {
                cls: sum(1 for a in arr_window if a[2] == cls)
                for cls in VEHICLE_TYPES
            },
        }
        self._samples.append(m)
        return m

    # ------------------------------------------------------------------
    # Access
    # ------------------------------------------------------------------
    def metrics(self) -> Dict:
        return self._samples[-1] if self._samples else {
            "time": 0.0, "occupancy_pct": 0.0, "overflow_count": 0,
            "active_vehicles": 0, "arrivals_per_min": 0.0,
            "departures_per_min": 0.0, "avg_park_duration": 0.0,
            "overflow_rate": 0.0, "misclassification_rate": 0.0,
            "arrivals_by_class": {c: 0 for c in VEHICLE_TYPES},
        }

    def series(self, name: str) -> List[float]:
        """Ring-buffer time series of one metric for sparkline rendering."""
        return [s.get(name, 0.0) for s in self._samples]

    # ------------------------------------------------------------------
    # A1 hook: exponentially-decayed demand per class
    # ------------------------------------------------------------------
    def demand_pressure(self, current_time: float) -> Dict[str, float]:
        """
        Per-class arrival pressure with exponential decay (half-life
        ARRIVALS_TAU/2 seconds). Used by the demand-aware allocator.
        """
        import math
        pressures = {cls: 0.0 for cls in VEHICLE_TYPES}
        half = ARRIVALS_TAU / 2
        for t, _, predicted, _ in self._arrivals:
            age = current_time - t
            if age < 0 or age > 10 * half:
                continue
            w = 0.5 ** (age / half)
            if predicted in pressures:
                pressures[predicted] += w
        return pressures

    # ------------------------------------------------------------------
    def _prune(self, current_time: float) -> None:
        horizon = WINDOW_SECONDS
        while self._arrivals and current_time - self._arrivals[0][0] > horizon:
            self._arrivals.popleft()
        while self._departures and current_time - self._departures[0][0] > horizon:
            self._departures.popleft()
