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

# Phase 3: 8-type system (adopted from teammate integration) — the 3 base
# categories plus 5 hybrids defined by binary traits (spoiler / open roof /
# pointed nose). BASE_VEHICLE_TYPES are the 3 physical parking sections;
# every type (base or hybrid) maps to exactly one section.
HYBRID_SPORT_SEDAN = "HYBRID_SPORT_SEDAN"
HYBRID_SUV_SPORT = "HYBRID_SUV_SPORT"
HYBRID_SEDAN_CABRIO = "HYBRID_SEDAN_CABRIO"
HYBRID_SUV_CABRIO = "HYBRID_SUV_CABRIO"
HYBRID_SUV_OPEN = "HYBRID_SUV_OPEN"

BASE_VEHICLE_TYPES = [SEDAN, SUV, SPORT]
HYBRID_VEHICLE_TYPES = [
    HYBRID_SPORT_SEDAN,
    HYBRID_SUV_SPORT,
    HYBRID_SEDAN_CABRIO,
    HYBRID_SUV_CABRIO,
    HYBRID_SUV_OPEN,
]

# Preferred parking section for each vehicle type (base & hybrid)
PREFERRED_SECTION = {
    SEDAN: SEDAN,
    SUV: SUV,
    SPORT: SPORT,
    HYBRID_SPORT_SEDAN: SEDAN,
    HYBRID_SUV_SPORT: SPORT,
    HYBRID_SEDAN_CABRIO: SEDAN,
    HYBRID_SUV_CABRIO: SUV,
    HYBRID_SUV_OPEN: SUV,
}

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
