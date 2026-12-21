from dataclasses import dataclass

APP_TITLE = "RUDRA • AI TRAFFIC BRAIN"
RUDRA_BLUE = "#0B5CAD"
JUNCTIONS = ["J1-Market", "J2-Circle", "J3-Station", "J4-Bus Stand", "J5-Hospital"]
APPROACHES = ["North", "East", "South", "West"]
VEHICLE_TYPES = ["bike", "auto", "car", "bus", "truck"]
PHASE_ORDER = ["North", "East", "South", "West"]

# Timing bands stated in the Team Rudra PDF.
GREEN_BANDS = {
    "Low": (10, 15),
    "Moderate": (20, 30),
    "High": (30, 45),
    "Very High": (45, 60),
}

@dataclass
class SimConfig:
    refresh_ms: int = 800
    history_len: int = 60
    forecast_horizon: int = 5
    cycle_clearance_yellow: int = 3
    cycle_clearance_all_red: int = 1
    max_queue_per_approach: int = 160
    emergency_priority_min_green: int = 25
