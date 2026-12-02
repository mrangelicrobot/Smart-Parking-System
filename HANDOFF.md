# HANDOFF.md — Smart Parking Management System

## Overview
A university project combining **Pattern Recognition**, **Artificial Intelligence**, and **Computer Graphics** in one visual simulation:
- Vehicles arrive at a 30-space parking lot
- Classified by type from an image (SEDAN/SUV/SPORT)
- Allocated a space by an AI allocator (CSP + utility + overflow)
- Routed by A* pathfinding
- Animated to their slot in a live Pygame view

## Current State
- **Phase**: Phase 1–2 complete, full end-to-end demo working
- **Tests**: 96/96 passing (pytest)
- **Last commit**: 161ea5e "Update project files"
- **Status**: Ready for Phase 3+ enhancements or maintenance

## Architecture
See `docs/ARCHITECTURE.md` for full details. Summary:
```
image → Recognition (518-dim features → Decision Tree)
      → AI (constraint filter → utility scoring → overflow policy)
      → A* route on the road grid
      → Graphics (animated car → slot → live UI)
```

**Critical invariant**: Only `src/integration/controller.py` (SimulationController) mutates `ParkingState`. The three modules (recognition, ai, graphics) share only `src/common/` and never import each other.

## How to Run
```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

# Optional: regenerate dataset
python "LAST CAR CG.py"

# Optional: retrain classifier (model already saved)
python -m src.recognition.train_model

# Run simulation
python main.py

# Run tests
python -m pytest tests/ -v
```

## Interface Contracts Between Modules

### `src/common/constants.py` — Single Source of Truth
- `VEHICLE_TYPES = ["SEDAN", "SUV", "SPORT"]`
- `DURATION_TIERS = ["SHORT", "MEDIUM", "LONG"]`
- `SLOT_POSITIONS` — slot_id → (row, col) grid mapping (immutable)
- Layout params: `ROWS=15`, `COLS=20`, `CELL_SIZE=50`, `PANEL_LEFT=1000`

### `src/common/models.py` — Data Classes
```python
@dataclass
class Vehicle:
    vehicle_id: str
    vehicle_type: str        # one of VEHICLE_TYPES
    duration_tier: str       # one of DURATION_TIERS
    slot_id: str | None = None
    arrival_time: float = 0.0
    original_category: str | None = None  # for overflow tracking

@dataclass
class ParkingSlot:
    slot_id: str             # e.g. "SEDAN-SHORT-01"
    section: str             # "SEDAN" | "SUV" | "SPORT"
    configured_tier: str     # "SHORT" | "MEDIUM" | "LONG"
    row: int
    col: int
```

### `src/common/state.py` — `ParkingState` (ONLY mutation point)
- `assign(vehicle, slot_id)` — raises if slot occupied or vehicle already has slot
- `depart(slot_id)` — frees slot, returns vehicle
- `get_slot(slot_id)` — read-only
- `vehicles` — dict[vehicle_id, Vehicle]
- `slots` — dict[slot_id, ParkingSlot]
- `stats()` — returns {free, occupied, overflow, by_section, by_tier}

### `src/recognition/predictor.py` — `predict_vehicle(image_path)`
```python
# Returns on success:
{
    "vehicle_type": "SEDAN" | "SUV" | "SPORT",
    "confidence": float,      # 0.0-1.0
    "probabilities": {"SEDAN": 0.x, "SUV": 0.x, "SPORT": 0.x}
}
# Returns on error:
{"vehicle_type": None, "error": "description"}
```

### `src/ai/allocator.py` — `assign_parking(state, vehicle_type, duration_tier)`
```python
# Returns:
{
    "success": bool,
    "slot_id": str | None,
    "path": list[tuple[int, int]] | None,  # A* path cells
    "vehicle_id": str,
    "vehicle_type": str,
    "is_overflow": bool
}
```
**Allocation order**: own section/requested tier → own section/fallback tier → overflow sections (with priority order).

### `src/ai/pathfinding.py` — `find_path(start, goal, obstacles)`
- A* on 4-directional grid with Manhattan heuristic
- Search bounds derived from start/goal
- Returns ordered list of (row, col) cells or None

### `src/integration/controller.py` — `SimulationController(state, use_recognition=True)`
- `spawn_vehicle(duration_tier)` → dict (same as allocator + recognition info)
- `tick(dt)` — advances internal clock, updates elapsed tiers
- `auto_departures(max_parked_seconds)` — removes vehicles exceeding time
- `clock` — current simulation time (seconds)
- `analytics` — dict with allocation stats
- `decision_log` — list of allocation decisions
- `last_event` — string for UI display
- `last_prediction` — last recognition result (if enabled)

## Known Issues
1. **scikit-learn version mismatch warning** — Model trained with sklearn 1.9.1, running with 1.6.1. Works but shows InconsistentVersionWarning. Consider retraining with current version.
2. **Dataset is synthetic** — Pygame-rendered geometric cars. 100% accuracy on this set only. Not a real-world classifier.
3. **No persistence** — In-memory state only. No database.
4. **No vehicle relocation** — Once parked, cars stay put. Elapsed tier changes are display-only.
5. **NumPy 2.5 deprecation warning** — joblib shape setting deprecated. Cosmetic only.

## TODO (Phase 3+ from PROJECT_MASTER_GUIDE.md)
- [ ] Camera pan/zoom (arrows/drag, mouse wheel, R to reset) — DONE in main.py
- [ ] Pause/resume (P), simulation speed x0.5..x4 (+/-) — DONE in main.py
- [ ] Manual spawn (SPACE), Reset (CTRL+R) — DONE in main.py
- [ ] Mouse hover tooltips and slot pinning (click) — DONE in main.py
- [ ] Toggleable overlays (slot IDs, paths, recognition, night mode) — DONE in main.py
- [ ] Real dataset with actual car photos
- [ ] Database persistence (SQLite)
- [ ] Safe vehicle relocation for rebalancing
- [ ] Multiple entry/exit points
- [ ] Payment simulation
- [ ] Performance metrics dashboard

## Where We Stopped
**Last session**: Phase 2 complete, all 96 tests passing. Main application runs with full Phase 3 UI features (camera, speed control, tooltips, overlays).

**Next session should**: 
1. Verify tests still pass
2. Decide on next enhancement (real dataset, persistence, relocation, etc.)
3. Or address the sklearn version warning by retraining

---

## SESSION LOG

### [2026-12-02] [OpenCode - Auto model]
- Request: Initialize AGENTS.md and HANDOFF.md for the Smart Parking System project (no prior handoff files existed)
- Changes: 
  - Created AGENTS.md with project overview, architecture, interface contracts, run instructions, and agent rules
  - Created HANDOFF.md with overview, current state, architecture, interface contracts, known issues, TODO, where we stopped, and this session log
- Interface changes: None (documentation only)
- Verified: Ran `python -m pytest tests/ -v` — 96/96 tests passing
- Broken or unfinished: None
- Next step: Await user confirmation before making any code changes
- Git commit: N/A (documentation files only, not yet committed)