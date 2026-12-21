import math
import numpy as np
from collections import defaultdict, deque
from config import JUNCTIONS, APPROACHES, VEHICLE_TYPES, SimConfig
from .scenario import SCENARIOS, spawn_mix

class IndianTrafficSimulator:
    """Self-contained mixed-traffic simulator for the live demo."""
    def __init__(self, cfg=None, seed=42):
        self.cfg = cfg or SimConfig()
        self.rng = np.random.default_rng(seed)
        self.tick = 0
        self.scenario_name = "Extreme Indian Mixed Traffic"
        self.emergency = None
        self._queues = {(j,a): float(self.rng.integers(8,35)) for j in JUNCTIONS for a in APPROACHES}
        self._speed = {(j,a): float(self.rng.uniform(12,36)) for j in JUNCTIONS for a in APPROACHES}
        self._history = defaultdict(lambda: deque(maxlen=self.cfg.history_len))
        self._events = deque(maxlen=100)
        self.last_states=[]

    def set_scenario(self, name):
        if name in SCENARIOS: self.scenario_name=name

    def inject_emergency(self, vehicle_type="Ambulance", origin="J1-Market", destination="J5-Hospital"):
        self.emergency = {"type":vehicle_type,"origin":origin,"destination":destination,"active":True,"tick":self.tick}
        self._events.appendleft({"tick":self.tick,"type":"EMERGENCY","message":f"{vehicle_type} detected at {origin} → {destination}"})

    def clear_emergency(self):
        if self.emergency:
            self._events.appendleft({"tick":self.tick,"type":"INFO","message":"Emergency corridor cleared"})
        self.emergency=None

    def snapshot(self, controller_plan=None):
        sc=SCENARIOS[self.scenario_name]
        self.tick += 1
        states=[]
        for ji,j in enumerate(JUNCTIONS):
            for ai,a in enumerate(APPROACHES):
                phase_bias = 1.0 + 0.18*math.sin(self.tick/9 + ji*0.8 + ai*0.5)
                base = (25 + 16*ji + 11*ai) * sc.multiplier * phase_bias
                if self.scenario_name == "Market Spillover" and ji in (0,1) and ai in (1,2): base *= 1.30
                arrivals = max(0, int(self.rng.normal(base, base*sc.randomness)))
                if sc.spillback and ji>0:
                    upstream = self._queues[(JUNCTIONS[ji-1], a)]
                    arrivals += int(upstream*sc.spillback*0.20)
                counts=spawn_mix(self.rng, arrivals)
                total=sum(counts.values())
                speed = max(4.0, self._speed[(j,a)] + self.rng.normal(0,2.3) - 0.012*self._queues[(j,a)])
                queue = max(0, min(self.cfg.max_queue_per_approach,
                    self._queues[(j,a)] + arrivals*0.42 - (controller_plan.get((j,a),0) if controller_plan else 18)*0.52))
                if self.scenario_name == "Monsoon / Low Visibility": speed *= 0.78
                density=min(1.0, total/150.0 + queue/220.0)
                wait=max(0.0, queue*1.45 + (35-speed)*0.8)
                gap=max(0.7, 7.0 - density*5.4 + self.rng.normal(0,0.35))
                emergency = bool(self.emergency and a == "East" and j == self.emergency["origin"])
                s={"junction":j,"approach":a,"counts":counts,"vehicle_count":total,
                   "avg_speed":round(float(speed),1),"queue_length":round(float(queue),1),
                   "density":round(float(density),3),"arrival_rate":float(arrivals),
                   "waiting_time":round(float(wait),1),"emergency":emergency,
                   "emergency_type":self.emergency["type"] if emergency else "",
                   "gap_seconds":round(float(gap),1)}
                self._queues[(j,a)]=queue; self._speed[(j,a)]=speed
                self._history[(j,a)].append(total)
                states.append(s)
        self.last_states=states
        return states

    def history(self): return self._history
    def events(self): return list(self._events)
