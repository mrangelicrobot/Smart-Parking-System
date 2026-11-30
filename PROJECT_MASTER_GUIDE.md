# Smart Parking Management System — Project Master Guide

> **Purpose of this document:** This is the shared source of truth for all six team members and for any AI assistant helping with the project. Read this file before creating, editing, or generating project code. Follow the agreed interfaces and do not invent a different architecture or silently change the requirements.

**Repository:** https://github.com/mrangelicrobot/Smart-Parking-System  
**Project language:** Python  
**Main visual framework:** Pygame  
**Team size:** 6  
**Current scope:** 30 parking spaces, 3 vehicle categories, time-based slot tiers, overflow/rebalancing, vehicle-type recognition, and pathfinding.

---

## 1. Project overview

We are building a small, visual **Smart Parking Management System** for a university project. It combines:

1. **Pattern Recognition:** identify a vehicle as Sedan, SUV, or Sport from an input image.
2. **Artificial Intelligence:** assign a suitable parking space according to vehicle category and parking duration, handle overflow and rebalancing, and calculate a route.
3. **Computer Graphics:** draw the parking lot and cars, animate vehicle movement, apply transformations, and display live slot states and statistics.

The aim is a working, understandable demonstration—not a large commercial parking platform. The simulation is intentionally limited to **30 spaces** so the team can finish, test, and explain it within the available project time.

### Main end-to-end demonstration

1. A vehicle arrives at the entrance.
2. The recognition module receives an image and predicts `SEDAN`, `SUV`, or `SPORT`.
3. The user/system supplies the expected parking duration: `SHORT`, `MEDIUM`, or `LONG`.
4. The AI module checks available spaces, applies allocation rules, and selects a suitable space.
5. The pathfinding module calculates a route from the entrance to that space.
6. The graphics module animates the vehicle along the returned route.
7. The chosen space becomes occupied and the UI statistics update.
8. If a section is full, the overflow policy is applied. When capacity becomes available in the vehicle's original section, the allocator restores the intended balance for subsequent decisions (and may recommend a move if the team later implements safe vehicle relocation).

---

## 2. Agreed system scope and terminology

### 2.1 Parking capacity and vehicle sections

There are **30 spaces**, divided into three vehicle sections:

| Vehicle category | Section capacity | Section border color |
|---|---:|---|
| Sedan | 10 | Blue |
| SUV | 10 | Green |
| Sport | 10 | Red |
| **Total** | **30** | — |

Use these exact internal category values:

- `SEDAN`
- `SUV`
- `SPORT`

Do not use inconsistent spellings such as `SportCar`, `sports`, or `sedan_car` in shared interfaces.

### 2.2 Time tiers

Each section has three intended duration tiers. The initial planning allocation is:

| Duration tier | Initial capacity per vehicle section | Duration threshold in the current demo | Slot fill color |
|---|---:|---|---|
| `SHORT` | 3 | Up to 10 seconds | White |
| `MEDIUM` | 4 | More than 10 and up to 20 seconds | Gray |
| `LONG` | 3 | More than 20 and up to 30 seconds | Black |
| **Total per section** | **10** | — | — |

These second-based thresholds are **demonstration timings**, not real-world parking durations. Keep them configurable so they can be changed without rewriting the allocation logic.

The section border color identifies the vehicle category. The slot fill color identifies the current duration tier/state. Do not confuse these two color systems.

### 2.3 Important interpretation of time-based color shifting

The current team proposal is:

- A vehicle starts in a `SHORT`-tier space, whose fill is white.
- When its elapsed parking time passes 10 seconds, its displayed tier/state changes to `MEDIUM` (gray).
- After 20 seconds, it changes to `LONG` (black).
- The vehicle does **not** physically move just because its elapsed time crossed a threshold.
- To preserve capacity for short-stay arrivals, the system may reclassify an available empty space from a longer tier to a shorter tier according to the agreed balancing policy.

**Implementation rule:** represent the vehicle's elapsed-time tier and the physical space's configured/available tier as separate data. Do not simply change a slot's color and accidentally overwrite its category or occupancy. The team must agree on the exact empty-space reclassification policy before coding it. A slot occupied by a car must never be treated as empty or allocated to another car.

### 2.4 Overflow and rebalancing

If a vehicle's normal section has no eligible free space:

1. Search the other sections for a free compatible space.
2. If the project policy allows it, assign a temporary overflow space.
3. Mark the assignment as overflow and preserve the vehicle's original category.
4. When a space becomes free in the vehicle's original section, restore balance for future assignments.

**MVP safety rule:** rebalancing should first mean updating allocation priority/capacity accounting for future arrivals. Do not animate an already parked car moving between spaces unless the team explicitly implements and tests that feature. Never change an occupied slot into a free slot merely to make the counts look balanced.

### 2.5 Recognition scope

The latest team specification asks Pattern Recognition to classify the **vehicle type**:

- Sedan
- SUV
- Sport

This is distinct from classifying a parking slot as free or occupied. Do not silently substitute one task for the other.

---

## 3. Pattern Recognition module

### Objective

Input: an image of one vehicle.  
Output: predicted vehicle category (`SEDAN`, `SUV`, or `SPORT`) and, if supported by the model, confidence scores.

### Proposed workflow

1. Load a labeled dataset or a controlled set of project images.
2. Preprocess images with OpenCV:
   - resize to a consistent size;
   - normalize/convert color spaces as required;
   - optionally extract edges/contours;
   - compute selected color and shape features.
3. Build a feature vector.
4. Train a Scikit-learn classifier such as Decision Tree or KNN.
5. Evaluate on held-out test data.
6. Save the trained model and preprocessing configuration.
7. Expose one stable prediction function for the main application.

### Feature-design caution: color versus vehicle type

The initial proposal mentions a dominant-color mapping (blue → Sedan, green → SUV, red → Sport) as well as shape characteristics. **Real vehicle paint color does not reliably determine vehicle body type.** A blue car can be an SUV, and a red car can be a Sedan.

Therefore:

- Prefer meaningful shape/body features for real vehicle-type recognition.
- Treat color as an auxiliary feature, not a reliable ground-truth rule.
- If the team intentionally uses the blue/green/red mapping for a controlled demonstration, document that it is a **synthetic project convention** and create matching labeled sample images. Do not claim it generalizes to real-world vehicles.
- Do not train on arbitrary car photos and expect the artificial color mapping to work.

Potential shape features include aspect ratio, contour proportions, roof/body silhouette, bounding-box dimensions, and other features that can actually be extracted consistently. Avoid claiming that features such as “open roof” or “rear spoiler” are detected unless the implementation really measures them.

### Dataset

Choose a dataset that contains labeled **vehicle images by body type** (Sedan/SUV/Sport), or create a small controlled dataset for the demo. A parking-occupancy dataset alone is not suitable for this classification task unless it also provides vehicle-type labels.

Record in `docs/DATASET_NOTES.md`:

- dataset name and source URL;
- license/usage conditions;
- classes and number of images per class;
- train/validation/test split;
- preprocessing and feature definitions;
- known limitations.

Do not commit a large dataset to Git unless the team agrees and repository limits/license allow it. Prefer a documented download/setup procedure or a small sample set.

### Model evaluation and output

Report at least:

- Accuracy
- Precision
- Recall
- F1-score
- Confusion matrix

Use a stratified train/test split where appropriate and avoid data leakage (near-duplicate images in both train and test sets).

Save Scikit-learn models as `.pkl` or preferably `.joblib`. `.h5` is not the normal Scikit-learn model format.

Suggested module contract:

```python
# src/recognition/predictor.py

def predict_vehicle(image_path: str) -> dict:
    """
    Returns:
    {
        "vehicle_type": "SEDAN",  # SEDAN | SUV | SPORT
        "confidence": 0.91,
        "probabilities": {
            "SEDAN": 0.91,
            "SUV": 0.06,
            "SPORT": 0.03
        }
    }
    """
```

If probabilities are not available from the selected classifier, return `None` for unavailable values rather than inventing confidence.

---

## 4. Artificial Intelligence module

### Objective

Allocate a suitable space based on:

- predicted vehicle category;
- requested duration tier;
- current space occupancy/availability;
- section capacity;
- overflow policy;
- route feasibility.

### Allocation sequence

1. Receive the vehicle category and requested duration.
2. Find free spaces in the matching vehicle section and requested tier.
3. If none are available, apply the agreed fallback order within the same section.
4. If the section has no suitable free spaces, evaluate overflow in other sections.
5. Score eligible candidate spaces and select the best one.
6. Reserve the selected space atomically in the simulation state.
7. Calculate a route to the selected space.
8. Return the assignment and route to Graphics.

### Candidate ranking / utility

The AI may rank eligible spaces using a transparent score. Example criteria:

- route cost or estimated travel distance;
- match to requested duration tier;
- whether the space is in the vehicle's preferred section;
- ease of exit, if modeled.

Keep hard constraints separate from preferences:

- **Hard constraint:** the slot must be free.
- **Hard constraint:** the slot must be reachable.
- **Hard constraint:** a category restriction must be respected unless overflow is explicitly enabled.
- **Preference:** shortest route or preferred duration tier.

A simple weighted score is acceptable for the first version, provided the weights and explanation are documented. Do not call a weighted rule system a trained machine-learning model. It is a utility-based decision mechanism.

### Required AI concepts to demonstrate

- **Agent / PEAS:** describe the parking agent's performance measure, environment, actuators, and sensors/inputs.
- **CSP / constraints:** enforce availability, category, duration-tier, and overflow rules.
- **Utility-based decision:** rank eligible spaces according to user/system preferences.
- **A\* search:** calculate a route through the parking-lot road graph/grid.
- **Dynamic rebalancing:** manage temporary overflow and restore intended allocation policy.

A* is for route finding; it is not itself the vehicle-type classifier and does not by itself decide which space is most suitable.

### Suggested module contract

```python
# src/ai/allocator.py

def assign_parking(
    vehicle_type: str,
    duration_tier: str,
    parking_state: dict
) -> dict:
    """
    Returns:
    {
        "success": True,
        "slot_id": "SEDAN-SHORT-01",
        "assigned_section": "SEDAN",
        "requested_section": "SEDAN",
        "is_overflow": False,
        "reason": "Available SHORT slot in the Sedan section."
    }
    """
```

```python
# src/ai/pathfinding.py

def find_path(start, goal, blocked_cells, grid):
    """
    Returns an ordered list of grid coordinates, or None if no route exists.
    Example: [(x0, y0), (x1, y1), ...]
    """
```

The exact argument types can be adjusted during implementation, but all team members must use the final agreed interface.

---

## 5. Computer Graphics module

### Objective

Create a clear 2D Pygame visualization of the 30-space parking lot.

### Required visual elements

- one entrance and one exit (the current design describes a single entry/exit area; confirm exact geometry during layout design);
- roads with a dark surface and white lane markings;
- three sections of 10 spaces each;
- section border colors:
  - Sedan: blue;
  - SUV: green;
  - Sport: red;
- slot fill colors for time tiers:
  - Short: white;
  - Medium: gray;
  - Long: black;
- geometrically drawn Sedan, SUV, and Sport cars;
- vehicle movement along the route received from AI;
- a UI panel showing total/free/occupied spaces by section and tier.

### Graphics and course concepts

Implement and document suitable course algorithms rather than relying entirely on built-in drawing calls. The exact selection must be checked against the official Computer Graphics syllabus. Potential applications:

- line drawing: DDA / Bresenham for selected lines;
- circle/ellipse drawing for wheels or indicators;
- polygon filling for slot/car bodies;
- 2D translation, rotation, and scaling for vehicle movement and orientation;
- clipping for objects crossing the viewport boundary;
- curves/splines only if they add a useful road/path visual.

Do not add 3D or VR merely for complexity. The agreed MVP is a 2D simulation unless the instructor's requirements make a specific 3D feature necessary.

### Suggested module contract

```python
# src/graphics/parking_view.py

def update_parking_view(parking_state: dict) -> None:
    """Update the visual state of the parking lot."""

def animate_vehicle(path: list[tuple[int, int]], vehicle_type: str) -> None:
    """Animate a vehicle along the path supplied by AI."""
```

These are conceptual interfaces; adapt them to the chosen Pygame class/event-loop design and document the final signatures.

---

## 6. Shared data model and integration contract

This section is critical. The three modules must agree on shared names and meanings before they are developed independently.

### Vehicle record

```python
vehicle = {
    "vehicle_id": "V001",
    "vehicle_type": "SEDAN",
    "duration_tier": "SHORT",
    "entry_time": 0.0,
    "assigned_slot_id": None
}
```

### Parking-space record

```python
slot = {
    "slot_id": "SEDAN-SHORT-01",
    "section": "SEDAN",
    "configured_tier": "SHORT",
    "occupied": False,
    "vehicle_id": None,
    "is_overflow": False,
    "position": (0, 0)
}
```

### State-management rules

- `slot_id` must be unique across all 30 spaces.
- `section` must be one of `SEDAN`, `SUV`, `SPORT`.
- `configured_tier` must be one of `SHORT`, `MEDIUM`, `LONG`.
- `occupied` is a boolean.
- An occupied slot must have a `vehicle_id`; a free slot must have `vehicle_id = None`.
- The same vehicle cannot occupy two slots.
- A slot cannot be assigned to two vehicles.
- A vehicle's actual elapsed-time tier must be tracked separately from the physical slot's configured tier.
- The Graphics module displays state; it must not independently make allocation decisions.
- The Recognition module predicts vehicle type; it must not directly modify parking occupancy.
- The AI module makes allocation/path decisions; it must not draw Pygame objects.
- A single central state/controller should coordinate changes to avoid conflicting updates.

### Event flow

```text
Image
  |
  v
Recognition.predict_vehicle()
  |
  v
Vehicle type + user duration choice
  |
  v
AI.assign_parking()
  |
  +----> AI.find_path()
  |
  v
Central application state
  |
  v
Graphics updates UI and animates vehicle
  |
  v
Arrival event marks slot occupied
  |
  v
Statistics and balancing state update
```

Do not create circular imports between `recognition`, `ai`, and `graphics`. Shared constants/data structures should live in a small common module.

---

## 7. Proposed repository structure

Use this structure as the target organization. Create folders/files gradually; do not create empty or duplicate files just to match the tree.

```text
Smart-Parking-System/
│
├── README.md
├── PROJECT_MASTER_GUIDE.md
├── requirements.txt
├── .gitignore
│
├── src/
│   ├── main.py
│   ├── config.py
│   ├── common/
│   │   ├── constants.py
│   │   ├── models.py
│   │   └── state.py
│   │
│   ├── recognition/
│   │   ├── preprocessing.py
│   │   ├── features.py
│   │   ├── train_model.py
│   │   ├── predictor.py
│   │   └── models/
│   │       └── .gitkeep
│   │
│   ├── ai/
│   │   ├── allocator.py
│   │   ├── constraints.py
│   │   ├── utility.py
│   │   └── pathfinding.py
│   │
│   ├── graphics/
│   │   ├── parking_view.py
│   │   ├── car.py
│   │   ├── animation.py
│   │   └── ui.py
│   │
│   └── database/
│       ├── db.py
│       └── schema.sql
│
├── data/
│   ├── README.md
│   ├── samples/
│   └── processed/
│
├── assets/
│   ├── images/
│   └── fonts/
│
├── tests/
│   ├── test_recognition.py
│   ├── test_allocator.py
│   ├── test_pathfinding.py
│   └── test_state.py
│
└── docs/
    ├── DATASET_NOTES.md
    ├── ARCHITECTURE.md
    └── TEST_PLAN.md
```

### File ownership

| Area | Primary owner | Main files |
|---|---|---|
| Graphics layout and rendering | Team member 1 | `src/graphics/parking_view.py`, `car.py` |
| Vehicle movement and UI | Team member 2 | `src/graphics/animation.py`, `ui.py` |
| Image preprocessing and dataset | Team member 3 | `src/recognition/preprocessing.py`, `data/`, `docs/DATASET_NOTES.md` |
| Features, classifier, evaluation | Team member 4 | `src/recognition/features.py`, `train_model.py`, `predictor.py` |
| AI allocation and pathfinding | Team member 5 | `src/ai/` |
| Integration, state, database, tests | Team member 6 | `src/common/`, `src/database/`, `tests/`, integration in `main.py` |

This is initial ownership, not permission to change another person's files without coordination. Members should agree on shared interfaces first. Member 6 coordinates integration but should not become the only person responsible for fixing everyone else's code.

---

## 8. Development rules for all team members and AI assistants

1. Read this guide before coding.
2. Work only inside the module assigned to you unless the team agrees otherwise.
3. Do not rename shared categories, keys, function names, or files without informing the team.
4. Do not duplicate shared classes/constants in multiple modules.
5. Do not put the entire application in one Python file.
6. Do not make Recognition, AI, and Graphics depend on each other's internal implementation. Use the agreed function interfaces and shared data models.
7. Do not add new frameworks, cloud services, paid APIs, hardware, or major features without team approval.
8. Do not replace the agreed 30-space design with a different capacity.
9. Do not silently change the overflow, duration, or color rules. If a rule is ambiguous, list the ambiguity and ask the team before implementing it.
10. Write small functions/classes and add a brief docstring for public functions.
11. Add or update tests for logic changes.
12. Before changing a shared file, pull the latest `main` and check whether another member has changed it.
13. Never commit `.venv/`, cache files, private credentials, or large unapproved datasets.
14. If an AI assistant proposes a different design, treat it as a suggestion—not an approved requirement.

### Prompt to give any AI assistant

Copy this prompt together with the guide:

> You are helping with our university Smart Parking Management System. First read the complete `PROJECT_MASTER_GUIDE.md`. Treat it as the source of truth. I am responsible for: **[write your assigned module here]**. Work only on that module unless I explicitly ask otherwise. Before writing code, tell me which files you intend to create or modify and how they connect to the documented interfaces. Preserve the agreed 30-space design, category names, time tiers, overflow rules, shared data model, and repository structure. Do not invent requirements or rewrite other modules. If the guide contains an ambiguity or contradiction, identify it and ask before making a design decision. Produce beginner-friendly steps, explain where each file belongs, and include a small test for each important function. Do not claim code has been added to GitHub; provide the files or exact Git commands unless you have confirmed repository access and the upload succeeded.

---

## 9. GitHub collaboration workflow

Repository URL:

```text
https://github.com/mrangelicrobot/Smart-Parking-System
```

### Initial setup

Each member clones the repository once:

```bash
git clone https://github.com/mrangelicrobot/Smart-Parking-System.git
cd Smart-Parking-System
```

Create and activate a virtual environment on Windows:

```powershell
python -m venv .venv
.venv\Scripts\activate
```

Install dependencies after `requirements.txt` is prepared:

```bash
pip install -r requirements.txt
```

### Branch workflow

Do not have all six members commit directly to `main`. Each member creates a branch for their task:

```bash
git switch main
git pull origin main
git switch -c feature/recognition-classifier
```

Use a branch name matching the task, for example:

- `feature/parking-layout`
- `feature/car-animation`
- `feature/image-preprocessing`
- `feature/vehicle-classifier`
- `feature/ai-allocation`
- `feature/integration`

After making and testing changes:

```bash
git status
git add path/to/your/changed/files
git commit -m "Add vehicle type classifier"
git push -u origin feature/vehicle-classifier
```

Then open a **Pull Request** on GitHub to merge the branch into `main`. Ask another member to review it, especially if shared files changed.

### If a member cannot use GitHub

They should send the changed files while preserving the exact folder structure, preferably as a ZIP. They must also include:

- their name/module;
- a short description of what changed;
- files added/modified;
- how to run/test the changes;
- any new dependencies.

The repository maintainer can review and commit the files. Do not accept unexplained full-project ZIP replacements that may overwrite other members' work.

### Commit hygiene

- Commit one logical task at a time.
- Use clear messages, e.g. `Add A* pathfinding`.
- Do not commit `.venv/`, `__pycache__/`, `.pyc`, temporary outputs, or local IDE settings.
- Do not commit real `.env` secrets.
- Keep large datasets outside Git unless approved; document how to obtain them.

---

## 10. Suggested `.gitignore`

```gitignore
# Python
__pycache__/
*.py[cod]
*.pyd
.Python
.pytest_cache/
.mypy_cache/

# Virtual environments
.venv/
venv/
env/

# IDE / OS
.vscode/
.idea/
.DS_Store
Thumbs.db

# Local secrets
.env

# Generated outputs
*.log
*.tmp
runs/
outputs/
```

Do not ignore the project's source files, documentation, small approved sample images, or `requirements.txt`.

---

## 11. Testing and acceptance checklist

The project is not complete merely because the window opens. Test the behavior of each module and the full workflow.

### Recognition

- [ ] The model returns only one of `SEDAN`, `SUV`, `SPORT`.
- [ ] Invalid/unreadable images are handled without crashing.
- [ ] Train/test separation is documented.
- [ ] Accuracy, precision, recall, F1, and confusion matrix are reported.
- [ ] The saved model can be loaded by the main application.
- [ ] Limitations of the color/shape features are explained honestly.

### AI and parking logic

- [ ] Exactly 30 unique spaces are initialized.
- [ ] Each vehicle section contains 10 spaces.
- [ ] Initial tier capacities per section follow the agreed 3/4/3 allocation, if retained.
- [ ] An occupied space cannot be allocated again.
- [ ] A vehicle cannot be assigned two spaces.
- [ ] Duration thresholds update the vehicle's elapsed-time tier correctly.
- [ ] Empty-space tier reclassification does not overwrite occupied spaces.
- [ ] Overflow is clearly marked and does not lose the vehicle's original category.
- [ ] Rebalancing restores the policy for future assignments.
- [ ] A* returns a valid path or reports that no route exists.

### Graphics

- [ ] All 30 spaces are visible and correctly grouped.
- [ ] Section border colors and tier fill colors are distinguishable.
- [ ] Cars are drawn with distinguishable body shapes.
- [ ] Translation/rotation are used appropriately for movement/orientation.
- [ ] The car follows the path returned by AI.
- [ ] UI counts match the central parking state.

### Integration

- [ ] A vehicle image can produce a category prediction.
- [ ] The user/system can specify a duration tier.
- [ ] The AI can allocate a space and return a route.
- [ ] Graphics can animate the car to that space.
- [ ] Arrival marks the space occupied exactly once.
- [ ] Exit frees the correct space.
- [ ] Overflow and rebalancing scenarios can be demonstrated.

---

## 12. Suggested implementation order

Do not build all advanced features at once. Work in small, testable milestones.

### Milestone 1 — Shared foundation

- Confirm the 30-space layout and slot IDs.
- Create common constants and data models.
- Create the repository structure and `.gitignore`.
- Make a minimal Pygame window.

### Milestone 2 — Graphics prototype

- Draw the three sections and all 30 spaces.
- Draw a simple road, entrance, and exit.
- Draw one car of each category.
- Show basic free/occupied state and counters.

### Milestone 3 — AI logic independently

- Initialize 30 slot records.
- Implement category/tier allocation.
- Add overflow and rebalancing policy.
- Implement A* on a small grid/road graph.
- Test without Pygame first.

### Milestone 4 — Recognition independently

- Select and document a vehicle-type dataset.
- Preprocess images and extract features.
- Train and evaluate a baseline classifier.
- Save and load the model through `predict_vehicle()`.

### Milestone 5 — Integration

- Connect recognition output to AI allocation.
- Connect AI route output to Graphics animation.
- Update central state and UI on arrival/exit.
- Test full scenarios.

### Milestone 6 — Final polish

- Test normal allocation, full-section overflow, rebalancing, and no-route cases.
- Capture screenshots/demo video if useful.
- Prepare metrics, architecture diagram, and presentation.
- Ensure a clean clone can run using the documented setup steps.

---

## 13. Decisions that must be confirmed by the team

These points are not fully defined by the current notes. Do not silently guess:

1. **Dataset:** Which labeled Sedan/SUV/Sport dataset or controlled image set will be used? Confirm its license and whether it is downloadable within the team's internet/data limits.
2. **Color mapping:** Is blue→Sedan, green→SUV, red→Sport an intentional synthetic visual convention, or should recognition rely on body shape? The team must not present arbitrary paint color as a reliable real-world vehicle-type feature.
3. **Tier transitions:** When a parked vehicle crosses 10 or 20 seconds, does only its displayed elapsed-time tier change, or should the system also reclassify an empty space to preserve the tier capacity? Define the exact policy.
4. **Overflow rebalancing:** Does rebalancing affect only future allocation, or should an overflow vehicle be physically moved to a newly free home-section space? The MVP recommendation is allocation rebalancing only.
5. **Duration input:** Is the duration tier selected by the user, or estimated by the system? The MVP recommendation is user-selected.
6. **Recognition fallback:** What happens if the classifier confidence is low? The MVP can ask the user to choose the vehicle type manually.
7. **Database:** Is SQLite required, or is in-memory state sufficient for the demonstration? Start with in-memory state unless persistence is specifically required.
8. **Graphics syllabus mapping:** Select the exact drawing/transformation algorithms to demonstrate based on the instructor's official Computer Graphics requirements.

Record final decisions in `docs/ARCHITECTURE.md` and update this guide only when the team agrees.

---

## 14. Final project principle

**One shared system, three separate modules, one agreed data contract.**

- Pattern Recognition tells the system **what type of vehicle arrived**.
- AI decides **where it should park and which route it should take**.
- Computer Graphics shows **the parking lot, vehicle, movement, and live system state**.

Keep the first working version small and reliable. Add optional complexity only after the complete end-to-end demonstration works.
