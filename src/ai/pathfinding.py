"""
A* pathfinding on the parking-lot road grid (AI component).

The parking lot is modeled as a 2D grid of cells. Roads are walkable;
slot cells and walls are blocked.  A* finds the route from the entrance
to the slot's road-adjacent cell.

Public API:
  build_grid(state, slot_positions) -> Grid
  find_path(start, goal, blocked_cells, grid) -> list or None
"""

import heapq
from typing import Dict, FrozenSet, List, Optional, Set, Tuple

Cell = Tuple[int, int]

# 4-directional movement (up/down/left/right)
_NEIGHBORS: Tuple[Cell, ...] = ((0, 1), (0, -1), (1, 0), (-1, 0))


def manhattan(a: Cell, b: Cell) -> float:
    """Admissible heuristic for 4-directional grid movement."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def find_path(start: Cell, goal: Cell,
              blocked_cells: Set[Cell],
              grid: Optional[Tuple[int, int]] = None) -> Optional[List[Cell]]:
    """
    A* search from start to goal on a grid with blocked cells.

    Args:
        start: (x, y) starting cell — typically the entrance
        goal: (x, y) target cell — the stop cell in front of the slot
        blocked_cells: set of (x, y) cells that cannot be entered
        grid: optional (cols, rows) bounds; if omitted, derived from
              start/goal with a generous padding so the search is finite

    Returns:
        Ordered list of (x, y) coordinates from start to goal,
        or None if no route exists.
    """
    if start in blocked_cells or goal in blocked_cells:
        return None
    if start == goal:
        return [start]

    # Derive search bounds if not given explicitly
    if grid is not None:
        cols, rows = grid
        x_min, y_min = 0, 0
        x_max, y_max = cols - 1, rows - 1
    else:
        # Pad by manhattan distance to give the path room to route around obstacles
        pad = int(manhattan(start, goal)) + 20
        x_min = min(start[0], goal[0]) - pad
        y_min = min(start[1], goal[1]) - pad
        x_max = max(start[0], goal[0]) + pad
        y_max = max(start[1], goal[1]) + pad

    open_heap = [(manhattan(start, goal), 0.0, start)]
    g_cost = {start: 0.0}
    came_from: Dict[Cell, Cell] = {}
    closed: Set[Cell] = set()

    while open_heap:
        _, g, current = heapq.heappop(open_heap)

        if current == goal:
            return _reconstruct(came_from, current)

        if current in closed:
            continue
        closed.add(current)

        for dx, dy in _NEIGHBORS:
            nxt = (current[0] + dx, current[1] + dy)
            if nxt in blocked_cells or nxt in closed:
                continue
            # Stay within bounds
            if not (x_min <= nxt[0] <= x_max and y_min <= nxt[1] <= y_max):
                continue
            new_g = g + 1.0
            if new_g < g_cost.get(nxt, float("inf")):
                g_cost[nxt] = new_g
                came_from[nxt] = current
                heapq.heappush(open_heap,
                               (new_g + manhattan(nxt, goal), new_g, nxt))

    return None


def _reconstruct(came_from: Dict[Cell, Cell], current: Cell) -> List[Cell]:
    path = [current]
    while current in came_from:
        current = came_from[current]
        path.append(current)
    path.reverse()
    return path
