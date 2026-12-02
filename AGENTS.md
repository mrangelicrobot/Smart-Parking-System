# AGENTS.md — Smart Parking Management System

## Project Overview
A university project combining Pattern Recognition, Artificial Intelligence, and Computer Graphics in one visual simulation:
- Vehicles arrive at a 30-space parking lot
- Classified by type from an image (SEDAN/SUV/SPORT)
- Allocated a space by an AI allocator
- Routed by A* pathfinding
- Animated to their slot in a live Pygame view

## Architecture Summary
```
image → Recognition (518-dim features → Decision Tree)
      → AI (constraint filter → utility scoring → overflow policy)
      → A* route on the road grid
      → Graphics (animated car → slot → live UI)
```

**Key principle:** Only the central controller (`src/integration/controller.py`) mutates parking state. The three modules (recognition, ai, graphics) share only `src/common/` and never import each other.

## Module Responsibilities

| Module | Files | Responsibility |
|---|---|---|
| Common | `src/common/{constants,models,state}.py` | Agreed names, 30-slot state, tier rules |
| Recognition | `src/recognition/{preprocessing,features,train_model,predictor}.py` | image → SEDAN/SUV/SPORT + confidence |
| AI | `src/ai/{allocator,constraints,utility,pathfinding}.py` | slot allocation (CSP + utility), A* routing |
| Graphics | `src/graphics/{layout,car,parking_view,animation,ui}.py` | rendering, movement, UI panel |
| Integration | `src/integration/controller.py` | end-to-end arrival pipeline, clock, departures |

## Interface Contracts (Critical - Never Change Without Updating All Callers)

### `src/common/constants.py`
- `VEHICLE_TYPES = ["SEDAN", "SUV", "SPORT"]` — string literals used everywhere
- `DURATION_TIERS = ["SHORT", "MEDIUM", "LONG"]` — string literals used everywhere
- `SLOT_POSITIONS` mapping — single source of truth for slot_id → grid cell

### `src/common/models.py`
- `Vehicle(vehicle_id, vehicle_type, duration_tier, slot_id=None, arrival_time=0.0, original_category=None)`
- `ParkingSlot(slot_id, section, configured_tier, row, col)`

### `src/common/state.py` — `ParkingState`
- `assign(vehicle, slot_id)` — ONLY mutation point for occupancy
- `depart(slot_id)` — frees slot
- `get_slot(slot_id)` — read-only
- `vehicles` dict: vehicle_id → Vehicle
- `slots` dict: slot_id → ParkingSlot

### `src/recognition/predictor.py` — `predict_vehicle(image_path)`
Returns: `{vehicle_type: str, confidence: float, probabilities: dict}` or `{vehicle_type: None, error: str}`

### `src/ai/allocator.py` — `assign_parking(state, vehicle_type, duration_tier)`
Returns: `{success: bool, slot_id: str|None, path: list|None, vehicle_id: str, vehicle_type: str, is_overflow: bool}`

### `src/ai/pathfinding.py` — `find_path(start, goal, obstacles)`
Returns: list of (row, col) cells or None

### `src/integration/controller.py` — `SimulationController`
- `spawn_vehicle(duration_tier)` → dict with success, slot_id, path, vehicle_id, vehicle_type, is_overflow
- `tick(dt)` — advances clock, tier progression
- `auto_departures(max_parked_seconds)` — removes vehicles exceeding time

## How to Run

```bash
# Setup
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

# Optional: retrain model (already trained)
python -m src.recognition.train_model

# Run simulation
python main.py

# Run tests (96 tests)
python -m pytest tests/ -v
```

## Controls in Simulation
- **SPACE** — spawn vehicle immediately
- **ESC** — quit
- **P** — pause/resume
- **+/-** — simulation speed (0.5x, 1x, 2x, 4x)
- **R** — reset camera
- **CTRL+R** — full simulation reset
- **Mouse wheel** — zoom
- **Mouse drag** — pan camera
- **Click slot** — pin/unpin tooltip

## Rules for All Agents

1. **Read AGENTS.md and HANDOFF.md first** before making any changes
2. **Never rename or change a public function, class, or parameter** without searching the whole project for every caller and updating them all in the same change
3. **Run tests after every change** — never claim something works without running it
4. **Never leave code in a broken state** between steps
5. **If a request conflicts with HANDOFF.md design decisions**, report it before changing
6. **After each step**: run tests, git commit, update HANDOFF.md SESSION LOG
7. **Never edit old SESSION LOG entries** — only append
8. **No API keys, tokens, or passwords** in any file
9. **Mark unverified items** as "unverified"