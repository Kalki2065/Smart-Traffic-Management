from dataclasses import dataclass
import numpy as np
from config import VEHICLE_TYPES

@dataclass
class Scenario:
    name: str
    multiplier: float = 1.0
    spillback: float = 0.0
    randomness: float = 0.12
    emergency_ready: bool = False

SCENARIOS = {
    "Extreme Indian Mixed Traffic": Scenario("Extreme Indian Mixed Traffic", 1.55, 0.18, 0.15, False),
    "Normal City Peak": Scenario("Normal City Peak", 1.15, 0.08, 0.10, False),
    "Market Spillover": Scenario("Market Spillover", 1.30, 0.38, 0.16, False),
    "Monsoon / Low Visibility": Scenario("Monsoon / Low Visibility", 1.10, 0.10, 0.20, False),
}

def spawn_mix(rng, base):
    weights = np.array([0.46, 0.18, 0.26, 0.06, 0.04])
    raw = rng.multinomial(max(1, int(base)), weights)
    return {k:int(v) for k,v in zip(VEHICLE_TYPES, raw)}
