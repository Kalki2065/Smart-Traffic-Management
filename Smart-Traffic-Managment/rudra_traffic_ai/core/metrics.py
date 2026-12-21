import numpy as np

def compute_metrics(states):
    if not states: return {}
    total=sum(s['vehicle_count'] for s in states)
    queue=sum(s['queue_length'] for s in states)
    wait=float(np.mean([s['waiting_time'] for s in states]))
    speed=float(np.mean([s['avg_speed'] for s in states]))
    throughput=total*max(0.3,min(1.7,speed/25.0))
    stops=sum(1 for s in states if s['avg_speed']<9)
    idle=sum(max(0,s['queue_length'])*0.016 for s in states)
    emissions=(idle*2.31 + total*0.012*(45/max(10,speed)))
    return {'vehicles':total,'queue':queue,'waiting_time':wait,'throughput':throughput,'stops_per_vehicle':stops/max(1,len(states)), 'fuel_idle':idle,'emissions':emissions}
