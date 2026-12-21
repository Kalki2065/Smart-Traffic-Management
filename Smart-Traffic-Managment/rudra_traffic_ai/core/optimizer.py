import numpy as np
from config import GREEN_BANDS, APPROACHES, PHASE_ORDER


def congestion_label(vehicle_count, queue_length, speed):
    score=vehicle_count + queue_length*0.75 + max(0,25-speed)*1.6
    if score < 38: return "Low"
    if score < 75: return "Moderate"
    if score < 120: return "High"
    return "Very High"


def green_from_band(label, pressure):
    lo,hi=GREEN_BANDS[label]
    return int(round(lo+(hi-lo)*float(np.clip(pressure,0,1))))


def optimize(states, forecasts=None, emergency=None, safety=True):
    by={ (s['junction'],s['approach']):s for s in states }
    forecasts=forecasts or {}
    plan={}; explanations={}; labels={}
    for key,s in by.items():
        pred=sum(forecasts.get(key,[s['vehicle_count']]))/max(1,len(forecasts.get(key,[1])))
        label=congestion_label(s['vehicle_count'],s['queue_length'],s['avg_speed'])
        labels[key]=label
        pressure=np.clip((0.50*s['density'] + 0.25*s['queue_length']/120 + 0.15*s['arrival_rate']/100 + 0.10*s['waiting_time']/120) + 0.012*max(0,pred-s['vehicle_count']),0,1)
        g=green_from_band(label, pressure)
        reasons=[f"{label} traffic",f"queue {s['queue_length']:.0f}",f"arrival {s['arrival_rate']:.0f}/min",f"speed {s['avg_speed']:.0f} km/h"]
        if pred > s['vehicle_count']*1.12:
            g=min(60,g+5); reasons.append("forecast sees near-term demand rise")
        if s['gap_seconds']<1.4:
            g=max(10,g-3); reasons.append("short safety gap");
        if emergency and s['junction'] in emergency['corridor'] and s['approach']==emergency['approach']:
            g=max(g,45); reasons=["EMERGENCY PRIORITY","green corridor clearance"]
        if safety:
            g=max(10,min(60,g))
        plan[key]=int(g); explanations[key]="; ".join(reasons[:4])
    return plan, explanations, labels
