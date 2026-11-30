# Architecture — Smart Parking Management System

**Last updated:** 2026-12-01
**Status:** Phase 1–2 complete; end-to-end demo working

## 1. System overview

Three independent modules plus a shared foundation, wired together by a
single central controller (PROJECT_MASTER_GUIDE.md section 6):

```
                       ┌──────────────────────┐
        image ────────► │ Recognition module   │
                       │ src/recognition/     │
                       └──────────┬───────────┘
                                  │ vehicle_type
                                  v
                       ┌──────────────────────┐
   duration choice ───► │ AI module            │
                       │ src/ai/              │
                       └──────────┬───────────┘
                                  │ slot_id + route
                                  v
                       ┌──────────────────────┐
                       │ Central state        │  src/common/state.py
                       │ (only mutation point)│  owned by controller
                       └──────────┬───────────┘
                                  │ read-only
                                  v
                       ┌──────────────────────┐
                       │ Graphics module      │
                       │ src/graphics/        │
                       └──────────────────────┘
```

No circular imports: `recognition`, `ai`, and `graphics` never import each
other. They share only `src/common/` (constants, models, state) and are
coordinated by `src/integration/controller.py`.

## 2. Module responsibilities

| Module | Files | Responsibility |
|---|---|---|
| Common | `src/common/{constants,models,state}.py` | Agreed names, 30-slot state, tier rules |
| Recognition | `src/recognition/{preprocessing,features,train_model,predictor}.py` | image → SEDAN/SUV/SPORT + confidence |
| AI | `src/ai/{allocator,constraints,utility,pathfinding}.py` | slot allocation (CSP + utility), A* routing |
| Graphics | `src/graphics/{layout,car,parking_view,animation,ui}.py` | rendering, movement, UI panel |
| Integration | `src/integration/controller.py` | end-to-end arrival pipeline, clock, departures |

## 3. Recognition pipeline

1. **Preprocessing** — load (OpenCV), resize 100×100 (INTER_AREA),
   normalize [0,1] float32, BGR→HSV. Optional augmentation
   (brightness ±20%, rotation ±5°, flip 50%).
2. **Features** (518 dims) — 512-dim L1-normalized HSV histogram (8×8×8)
   + 6 shape features: spoiler, roof openness, nose pointedness,
   aspect ratio (÷4 normalized), compactness, extent. Shape features
   operate on a body mask (pixels differing from the known background
   color), so they measure geometry, not paint.
3. **Classifier** — Decision Tree (max_depth 10) and KNN (k=5, distance
   weighted) trained on 150 synthetic images (50/class). 5-fold
   stratified CV; best model saved as
   `models/vehicle_classifier.joblib` (joblib, NOT .h5).
4. **Inference** — `predict_vehicle(image_path)` returns
   `{vehicle_type, confidence, probabilities}`; batch variant available.
   Errors return `{vehicle_type: None, error: ...}` instead of raising.

**Honest limitation:** the dataset is synthetically rendered
(`LAST CAR CG.py`), so the geometric features are deterministic and
accuracy is 100% on it. This is a controlled project demonstration,
not a real-world vehicle classifier; body color is only an auxiliary
feature, never a ground-truth rule.

## 4. Parking state model

- 30 slots: 10 per section (SEDAN blue, SUV green, SPORT red),
  each split 3 SHORT / 4 MEDIUM / 3 LONG.
- Slot ID format: `{SECTION}-{TIER}-{NN}` numbered within each
  (section, tier) pair, e.g. `SUV-MEDIUM-01`.
- Vehicle elapsed-time tier (SHORT→MEDIUM→LONG at 10s/20s) is stored on
  the *vehicle*, separate from the slot's configured tier. Slot fill
  color shows the occupant's elapsed tier when occupied, configured
  tier when free. Occupancy is never changed by tier transitions.
- Occupancy invariants enforced in `ParkingState.assign`:
  occupied slot can't be re-assigned; a vehicle can't hold two slots.

## 5. Allocation and routing

- **Hard constraints** (`constraints.py`): slot free, reachable,
  category restriction (bypassed only via the agreed overflow policy).
- **Utility** (`utility.py`): transparent weighted score — own section
  +10, tier match +5, lower slot number preferred, overflow penalty −3.
  This is a rule-based utility function, not a trained model.
- **Order** (`allocator.py`): own section / requested tier → own
  section / fallback tier → overflow sections (SUV before SPORT for
  SEDAN, etc.). Overflow assignments are marked and preserve the
  vehicle's original category.
- **A\*** (`pathfinding.py`): 4-directional grid search with Manhattan
  heuristic; search bounds derived from start/goal so no-route cases
  terminate. Returns the ordered cell list or None.

## 6. Graphics

- Grid layout in `src/graphics/layout.py`: 20×15 cells of 50px,
  central road column, three 4-row section bands, entrance top /
  exit bottom. `SLOT_POSITIONS` is the single mapping slot_id → cell.
- Cars drawn as polygons with manual 2D rotation/translation
  (`car.py`); movement is pixel-interpolated between path cells with
  heading-based rotation (`animation.py`).
- UI panel shows totals, per-section free/occupied, tier color legend,
  simulation clock, and the last event.

## 7. Decisions log (from guide section 13)

1. **Dataset:** synthetic Pygame-rendered set, 150 images (50/class),
   committed under `data/raw_dataset/`.
2. **Color mapping:** recognition uses shape-first features; body
   paint color is auxiliary only. Blue/green/red is a *visual section
   convention*, not a classification rule.
3. **Tier transitions:** elapsed tier changes are display-only; empty
   space reclassification is **not** implemented (would need explicit
   team sign-off, per guide).
4. **Overflow rebalancing:** allocation-level only. Parked cars are
   never moved; future assignments simply prefer the home section
   again once space frees up.
5. **Duration input:** user/agent-selected at spawn (demo randomizes
   weighted 50/30/20 SHORT/MEDIUM/LONG).
6. **Recognition fallback:** if recognition fails, the demo falls
   back to the known true type (documented demo convention); MVP
   would prompt the user.
7. **Database:** in-memory state only; no persistence in this phase.
8. **Graphics syllabus:** polygon fill, translation, rotation,
   scaling, line drawing (lane markings) implemented; clipping and
   curve algorithms not required by the current layout.

## 8. Running

```bash
pip install -r requirements.txt
python -m src.recognition.train_model   # only needed once (model already saved)
python main.py                          # Pygame simulation
python -m pytest tests/                 # 96 tests
```
