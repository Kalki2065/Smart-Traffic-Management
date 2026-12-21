"""Minimal TraCI adapter skeleton. Requires a local SUMO installation."""
import os

def run_sumo(sumocfg, steps=600, controller=None):
    if not os.getenv('SUMO_HOME'):
        raise RuntimeError('SUMO_HOME is not set. Install SUMO and set SUMO_HOME first.')
    import sys
    sys.path.append(os.path.join(os.environ['SUMO_HOME'],'tools'))
    import traci
    traci.start(['sumo','-c',sumocfg])
    try:
        for step in range(steps):
            traci.simulationStep()
            if controller:
                controller(traci, step)
    finally:
        traci.close()
