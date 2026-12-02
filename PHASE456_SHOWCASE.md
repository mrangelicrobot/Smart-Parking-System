# Phase 4–6: Showcase Additions for Three Instructors

> Status: **Planned**
> Target: AI instructor, Pattern Recognition instructor, Computer Graphics instructor
> Context: The end-to-end demo (Phase 1–5) is complete and running. These phases add the academic/explanatory layers each instructor needs to demonstrate competence.

---

## Phase 4 — AI Showcase: Agent & Decision Transparency

**Goal:** Make the AI module look like a real agent making reasoned decisions.

### 4.1 Agent Inspector Panel
- Add a small inspector panel (top-right corner of the lot view, or bottom of the UI panel) that shows:
  - **Agent name / ID:** e.g. `ParkAgent-01`
  - **Performance measure:** e.g. `minimize entry_time_to_assigned_slot`
  - **Environment state:** occupancy snapshot at decision time
- Read-only (never mutates state per shared data contract).

### 4.2 Search / Decision Log
- Log every allocation decision:
  - Search method: `A*` with Manhattan heuristic, 4-directional grid
  - Steps considered (candidate slots scored, ranked)
  - Selected slot + **reason** string
- Render the log in the event log area with color coding.

### 4.3 Agent Type Semantics
- When using the demand-based strategy, show in the decision log:
  - `Agent selected OVERFLOW -> SUV section because demand pressure (SPORT) < capacity headroom`.
- Expose a toggle in the UI: `Strategy: baseline | demand`.

---

## Phase 5 — Pattern Recognition Showcase: Explainability

**Goal:** Show the recognition pipeline working like a real classifier, not just giving answers.

### 5.1 Prediction Inspector
- On arrival, store/push the last prediction details:
  - Raw image path / thumbnail
  - Predicted type + confidence
  - Full probability vector (SEDAN/SUV/SPORT)
  - Feature values used (spoiler, roof, nose, shape metrics) if accessible
- UI: a small pop-up or overlay showing:
  - The input image (resized thumbnail)
  - The feature extraction readout
  - Probability bar chart

### 5.2 Low-Confidence Fallback Demo
- If the classifier confidence < threshold, log the fallback decision explicitly
  (currently fallback exists; make it instructor-visible).

---

## Phase 6 — Computer Graphics Showcase: Algorithm Audit

**Goal:** Demonstrate the Computer Graphics techniques actually used.

### 6.1 Graphics Debug Overlay
- Toggleable debug mode (keyboard `F3` or UI checkbox) that draws:
  - Bounding box of the currently selected vehicle
  - The path polyline with segment count
  - Grid coordinates overlay (slot positions)

### 6.2 Drawing-method provenance
- In the architecture doc / console, note which techniques map to the syllabus:
  - Polygon fill -> `_rect_poly` / body polygons
  - Line drawing -> `pygame.draw.line` (could mention DDA/Bresenham implemented manually if needed)
  - 2D rotation/translation -> `_xf()` transform matrix
  - Scaling -> `scale` param
- (Optional) Add a wireframe rendering toggle for cars.

---

## Execution order

| Order | Phase | Depends on | Status |
| :--- | :--- | :--- | :--- |
| 1 | Phase 4 | Existing allocator/controller | Pending |
| 2 | Phase 5 | Existing predictor/controller | Pending |
| 3 | Phase 6 | Existing layout/animation | Pending |

---

## Sign-off needed from you

1. Confirm the exact UI placement / naming for the AI inspector panel.
2. Confirm whether the Pattern instructor wants the feature-level breakdown in the same inspector or a separate screen.
3. Confirm whether the Graphics debug overlay should be wireframe-only or include bounding boxes + grid.

Once you confirm these details, I will implement Phase 4 next.
