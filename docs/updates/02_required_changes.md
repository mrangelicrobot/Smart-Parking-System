# 02: Required Changes

## Objective
Simplify the UI and layout of `Smart-Parking-System` to match the look shown in `2.png` (from `Smart-Parking-System-2`).

## Visual Target Comparison
- **Current (1.png):** Dark background, complex section borders, detailed side panel with analytics and agent inspector.
- **Target (2.png):** Green background, simplified slot layout, different car labels, simplified status panel at top and right.

## Required Changes
1.  **Change Background:** Replace dark background with the green background seen in `2.png`.
2.  **Simplify Slot Layout:** Adjust slot rendering to the simpler boxed layout in `2.png`.
3.  **Update UI Panels:** Simplify the side panel and top status display.
4.  **Car Rendering:** Update car rendering to match the labels/style in `2.png`.

## Next Steps
- Compare `src/graphics/` files between projects.
- Identify rendering functions responsible for background, slot, and UI drawing.
- Plan the modifications for `src/graphics/parking_view.py` and `src/graphics/ui.py`.
