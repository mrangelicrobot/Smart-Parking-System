"""
Shared constants for the Smart Parking Management System.

All modules (recognition, ai, graphics, integration) import from here.
Never duplicate these values in another module — this is the single
source of truth for the whole application.
"""

# ---------------------------------------------------------------------------
# Vehicle categories (internal values used across all modules)
# ---------------------------------------------------------------------------
SEDAN = "SEDAN"
SUV = "SUV"
SPORT = "SPORT"

VEHICLE_TYPES = [SEDAN, SUV, SPORT]

# Section border colors (RGB) — identifies the vehicle category
SECTION_COLORS = {
    SEDAN: (60, 120, 255),   # Blue
    SUV: (60, 180, 80),      # Green
    SPORT: (220, 70, 70),    # Red
}

# ---------------------------------------------------------------------------
# Duration tiers
# ---------------------------------------------------------------------------
SHORT = "SHORT"
MEDIUM = "MEDIUM"
LONG = "LONG"

DURATION_TIERS = [SHORT, MEDIUM, LONG]

# Seconds-based thresholds for the DEMO (not real-world parking durations).
# A vehicle's elapsed-time tier changes when its parked time crosses these.
SHORT_MAX_SECONDS = 10.0
MEDIUM_MAX_SECONDS = 20.0
LONG_MAX_SECONDS = 30.0

# Slot fill colors — identifies the current duration tier/state
TIER_FILL_COLORS = {
    SHORT: (240, 240, 240),   # White
    MEDIUM: (140, 140, 140),  # Gray
    LONG: (30, 30, 30),       # Black
}

# Initial tier capacities per vehicle section (3 + 4 + 3 = 10)
TIER_CAPACITY = {
    SHORT: 3,
    MEDIUM: 4,
    LONG: 3,
}

# ---------------------------------------------------------------------------
# Parking layout
# ---------------------------------------------------------------------------
TOTAL_SLOTS = 30
SLOTS_PER_SECTION = 10
SECTION_CAPACITY = {SEDAN: 10, SUV: 10, SPORT: 10}

# Slot ID format: {SECTION}-{TIER}-{NN}
# e.g. "SEDAN-SHORT-01"

# Overflow search order between sections
OVERFLOW_ORDER = {
    SEDAN: [SUV, SPORT],
    SUV: [SEDAN, SPORT],
    SPORT: [SEDAN, SUV],
}

# ---------------------------------------------------------------------------
# UI / window
# ---------------------------------------------------------------------------
WINDOW_WIDTH = 1200
WINDOW_HEIGHT = 700
FPS = 60

# Colors used by graphics
ROAD_COLOR = (45, 48, 55)
LANE_MARKING_COLOR = (230, 230, 230)
ENTRANCE_COLOR = (250, 200, 60)
BACKGROUND_COLOR = (25, 27, 32)
PANEL_BG_COLOR = (35, 38, 45)
TEXT_COLOR = (235, 235, 235)
