from dataclasses import dataclass, field
from typing import Dict, List

@dataclass
class ApproachState:
    junction: str
    approach: str
    counts: Dict[str, int]
    vehicle_count: int
    avg_speed: float
    queue_length: float
    density: float
    arrival_rate: float
    waiting_time: float
    emergency: bool = False
    emergency_type: str = ""
    gap_seconds: float = 2.5
    green_recommendation: int = 0
    congestion: str = "Low"
    forecast_counts: List[float] = field(default_factory=list)

@dataclass
class SignalState:
    junction: str
    active_approach: str
    color: str
    remaining_seconds: float
    green_seconds: int
    plan_reason: str
    emergency: bool = False
