# Phase 3: Graphics/UI Upgrade + AI Mechanisms — Implementation Task Breakdown

**Created:** 2026-12-01
**Status:** In Progress
**Depends on:** Phase 2 complete (79/79 tasks), 8-type car renderer, 240-image dataset, classifier at 100%

---

## Overview

Phase 3 has two tracks that meet in the simulation:

- **Track G — Graphics & UI:** richer renderer, camera, interactivity, a real control panel.
- **Track A — AI & Recognition:** smarter allocation, live recognition overlay, additional classifiers, parking analytics.

Tracks are independent except where noted; components inside a track are sequential.

---

## Track G — Graphics & UI

### Component G1: Camera system — `src/graphics/camera.py`
- [ ] `Camera` class: world→screen transform with pan (arrow keys / drag) and zoom (wheel / +-), clamped to lot bounds
- [ ] All draw calls (roads, slots, cars, animations) routed through the camera transform
- [ ] Mouse hover/click hit-testing uses the inverse transform
- [ ] **Acceptance:** zoom/pan smooth at 60 FPS; parked cars and slots stay pixel-accurate at any zoom

### Component G2: Rendering upgrades — `src/graphics/parking_view.py`, `car.py`
- [ ] Anti-aliased polygon outlines (`pygame.gfxdraw`) for cars and section borders
- [ ] Sub-surface texture fills: asphalt noise for roads, painted-slot look (double line + corner ticks) for slots
- [ ] Entrance/exit animated barriers (rotate open when a car passes, close after)
- [ ] Soft drop shadows under moving and parked cars (offset dark ellipse/poly)
- [ ] Headlight cones on moving cars at night (see G5)
- [ ] **Acceptance:** visual demo shows distinct materials; no rendering artifacts at zoom extremes

### Component G3: Interactivity — `src/graphics/interaction.py`
- [ ] Hover a slot → tooltip: slot_id, tier, section, occupant vehicle_id, elapsed time
- [ ] Hover a moving/parked car → tooltip: type, confidence of its recognition, time parked
- [ ] Click a slot → pin its details in the side panel (un-pins on second click)
- [ ] Click a car → highlight its path polyline
- [ ] **Acceptance:** tooltips follow the mouse, correct under pan/zoom, never leak off-screen

### Component G4: Control panel & HUD — `src/graphics/ui.py` (rewrite)
- [ ] Button row: Pause/Resume (P), Speed ×0.5/×1/×2/×4, Spawn (S), Reset
- [ ] Toggle checkboxes: show slot IDs, show paths, show tier fills, night mode, recognition overlay
- [ ] Scrolling event log (last 20 events, color-coded: arrival/departure/overflow/error)
- [ ] Live mini-occupancy bar charts per section (free/occupied/overflow)
- [ ] Recognition overlay mode: label above each parked car with `TYPE conf%` (from Track A)
- [ ] **Acceptance:** all controls clickable; keyboard shortcuts listed in an on-screen legend

### Component G5: Day/night cycle — `src/graphics/lighting.py`
- [ ] Global time-of-day parameter t∈[0,24h); tint overlay interpolates dawn→day→dusk→night
- [ ] Street-lamp posts render at fixed lot positions with light pools at night
- [ ] Car headlight cones visible at night; slot fills brightened under lamps
- [ ] **Acceptance:** cycle runs over ~2 min of demo time; daytime look matches current palette

### Component G6: Tests — `tests/test_graphics_phase3.py`
- [ ] Camera: world↔screen round-trip, zoom clamps, pan clamps
- [ ] Interaction: hit-testing returns expected slot/car at known screen points
- [ ] Lighting: tint interpolation returns valid RGB at boundary times
- [ ] **Acceptance:** all tests pass; `python main.py` demo unaffected with default settings

---

## Track A — AI & Recognition Mechanisms

### Component A1: Demand-aware allocation — `src/ai/allocator.py` (extend)
- [ ] `DemandPredictor` (in `src/ai/demand.py`): rolling window of recent arrivals per class, exponential decay; predicts next-minute demand per section
- [ ] New strategy `assign_parking(strategy="demand")`: when own section is tight, prefer the overflow section with the lowest predicted pressure (not fixed `OVERFLOW_ORDER`)
- [ ] Keep `strategy="baseline"` = current behavior; strategy selectable from the UI
- [ ] **Acceptance:** synthetic pressure test (all-SPORT arrivals for 60s) shows demand strategy spreads overflow better than fixed order; unit tests for both strategies

### Component A2: Tier reclassification of free slots — needs sign-off item
- [ ] `state.reclassify_slot(slot_id, new_tier)` — allowed only when slot is free; adjusts configured_tier
- [ ] Background rule (configurable, default ON): when a section has 0 free slots in a tier but ≥2 free in another, reclassify one free slot
- [ ] **Acceptance:** rule triggers correctly under load; explicit test that occupied slots are never reclassified

### Component A3: Additional classifiers — `src/recognition/train_model.py` (extend)
- [ ] Add SVM (RBF) and RandomForest to the comparison; same CV harness as DT/KNN
- [ ] Model registry: keep best-by-macro-F1, persist per-model metrics to `models/metrics.json`
- [ ] **Acceptance:** training prints a 4-model comparison table; ≥ previous accuracy

### Component A4: Live recognition confidence — `src/integration/controller.py` (extend)
- [ ] `spawn_vehicle` stores `predicted_type`, `true_type`, `confidence`, `probabilities` on the Vehicle
- [ ] Misclassification event logged distinctly (type shown vs. type parked) — feeds UI overlay + analytics
- [ ] **Acceptance:** parked-car tooltip and overlay show real confidence; event log shows mispredictions

### Component A5: Parking analytics — `src/ai/analytics.py`
- [ ] Rolling metrics: arrivals/min, occupancy %, avg park duration, overflow rate, misclassification rate
- [ ] Time-series buffers (last N samples) exposed to the UI for sparkline rendering
- [ ] **Acceptance:** metrics update live; sparklines render in panel; unit tests on synthetic series

### Component A6: Tests — `tests/test_ai_phase3.py`
- [ ] Demand predictor: decaying counts, correct section pressure
- [ ] Reclassification rule: triggers/does-not-trigger cases
- [ ] Analytics: metric computations on fixed inputs
- [ ] **Acceptance:** full suite (existing 96 + new) green

---

## Progress Tracking

| Component | Tasks | Completed |
|-----------|-------|-----------|
| G1 Camera | 3 | 0 |
| G2 Rendering | 5 | 0 |
| G3 Interaction | 4 | 0 |
| G4 UI panel | 5 | 0 |
| G5 Lighting | 3 | 0 |
| G6 Graphics tests | 3 | 0 |
| A1 Demand allocation | 3 | 0 |
| A2 Tier reclassify | 2 | 0 |
| A3 Classifiers | 2 | 0 |
| A4 Confidence plumbing | 2 | 0 |
| A5 Analytics | 2 | 0 |
| A6 AI tests | 3 | 0 |

**Total: 37 tasks, 0 complete**

---

## Build order

1. G1 camera (foundation for all rendering work)
2. G2 rendering → G3 interaction (needs G1 hit-testing)
3. A4 confidence plumbing (small, unblocks G4's recognition overlay)
4. G4 control panel (consumes A4 + A5 toggles)
5. A1/A2/A5 in parallel with G5 lighting
6. G6 + A6 tests, full-suite run, commit

## Notes

- Commit after each component.
- Update this table as components complete.
- A2 implements the deferred "empty-space reclassification" from the decisions log — confirm the team sign-off mentioned there before enabling by default.
