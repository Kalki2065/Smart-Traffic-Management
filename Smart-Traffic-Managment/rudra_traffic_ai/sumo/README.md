# SUMO / TraCI integration

The main dashboard runs without SUMO so it is easy to demo.

To connect to SUMO, install SUMO separately and `pip install traci`.
Then adapt `sumo/runner.py` to your `.sumocfg` and lane IDs.

Suggested flow:

`SUMO -> TraCI vehicle/lane metrics -> RUDRA optimizer -> TraCI traffic light state`

The attached Team Rudra PDF explicitly lists SUMO as the digital twin used to simulate, compare, validate and deploy adaptive control logic.
