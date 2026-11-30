# Smart Parking Management System

A university project combining **Pattern Recognition**, **Artificial
Intelligence**, and **Computer Graphics** in one visual simulation:
vehicles arrive at a 30-space parking lot, are classified by type from
an image, allocated a space by an AI allocator, routed by A*, and
animated to their slot in a live Pygame view.

## Quick start

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -r requirements.txt

# (optional) regenerate the 150-image synthetic dataset
python "LAST CAR CG.py"

# (optional) retrain the classifier — model ships as
# models/vehicle_classifier.joblib
python -m src.recognition.train_model

# run the simulation
python main.py
```

## Controls

- **SPACE** — spawn a vehicle immediately
- **ESC** — quit
- Vehicles also arrive automatically every ~3 seconds

## What you'll see

- Three sections of 10 spaces: SEDAN (blue), SUV (green), SPORT (red)
- Slot fill colors show duration tier: white SHORT (<10s), gray MEDIUM
  (<20s), black LONG (<30s) — the fill shifts as a car's stay lengthens
- A side panel with free/occupied/overflow counts, tier legend, clock,
  and the latest event log
- Yellow dot markers on overflow-parked vehicles

## Architecture (short version)

```
image → Recognition (518-dim features → Decision Tree)
      → AI (constraint filter → utility scoring → overflow policy)
      → A* route on the road grid
      → Graphics (animated car → slot → live UI)
```

Only the central controller mutates parking state. Full details in
`docs/ARCHITECTURE.md`.

## Repository layout

```
src/common/       shared constants, data models, central state
src/recognition/  preprocessing, features, training, predictor
src/ai/           allocator, constraints, utility, pathfinding
src/graphics/     layout, car rendering, parking view, animation, UI
src/integration/  simulation controller
tests/            96 tests (pytest)
data/raw_dataset/ 150 synthetic vehicle images (50 per class)
models/           vehicle_classifier.joblib
```

## Testing

```bash
python -m pytest tests/ -v
```

96 tests cover preprocessing, feature extraction, training, the
predictor contract, state invariants, allocation (including overflow),
A* correctness, end-to-end integration, and headless graphics
rendering.

## Honesty note

The dataset is synthetically generated with a Pygame geometric
renderer, so classification accuracy is 100% on it — the geometric
features (open roof, spoiler, nose shape) are deterministic in the
generator. This is a controlled project demonstration, not a
real-world vehicle-type classifier.
