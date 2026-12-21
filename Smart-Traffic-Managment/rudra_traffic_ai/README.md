# RUDRA — AI-Driven Adaptive Traffic Signal Optimization

**Python prototype for a Smart India Hackathon-style demonstration**

This prototype turns the Team Rudra concept into a runnable, live dashboard focused on heterogeneous, high-density Indian traffic. It is designed for a laptop demo first; it does **not** directly control a real roadside controller.

## What is included

- Live synthetic multi-junction traffic with Indian mixed traffic classes: bikes, autos, cars, buses, trucks and pedestrians.
- **Real-time mode:** state estimation from vehicle counts, speed, queue, density and arrival rate.
- **Predictive Mode:** 5-minute horizon demand forecasting using a lightweight graph-aware ML forecaster. Neighbor-junction signals are included so the demo visibly behaves like a network instead of an isolated timer.
- **Emergency Mode:** ambulance/fire vehicle injection, emergency detection, fastest-route calculation, and a simulated coordinated green corridor.
- Adaptive green-time allocation based on the traffic-state score and the PDF timing bands (10–15 / 20–30 / 30–45 / 45–60 sec).
- Lane / approach prioritization, safety constraints, yellow/all-red clearance, and a deterministic fail-safe plan.
- Explainable decision panel: why an approach got more/less green time.
- KPI panel: waiting time, queue length, throughput, stops/vehicle, idling and estimated emissions.
- Congestion heatmap, network graph, signal-state timeline, and live event log.
- Optional camera adapter using OpenCV + Ultralytics YOLO/BoT-SORT if a compatible model and source are supplied.
- Optional SUMO/TraCI adapter for digital-twin integration.

## Quick start

### Windows / Linux / macOS

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python run.py
```

Then open the local Streamlit URL shown in the terminal.

## Demo script (recommended for judging)

1. Start with **Scenario = Extreme Indian Mixed Traffic** and keep **Predictive Mode = ON**.
2. Let the simulation run for 15–30 seconds. Show that green time follows demand instead of a fixed timer.
3. Toggle **Market Spillback** to create downstream pressure and show forecast-driven pre-adjustment.
4. Activate **Emergency Mode** and click **Inject Ambulance**.
5. Show the detected emergency, route, corridor junctions, current priority phase and the reason for the decision.
6. Open **Validation** and show before/after KPIs from the fixed-time baseline versus adaptive control.
7. Optionally upload a short camera clip in the **Camera Lab** to invoke YOLO when `ultralytics` and model weights are installed.

## Safety / prototype boundary

The signal commands in this repository are simulation commands only. A real installation requires certified controller interfaces, site-specific engineering, fail-safe hardware, traffic-police approval, safety validation, cybersecurity controls and field testing.

## Source alignment

The design is derived from the attached Team Rudra PDF: CCTV -> detection -> analysis -> prediction -> optimization -> signal; vehicle count/type/speed, queue, density, arrival rate, waiting time; predictive 5–10 minute demand; emergency priority; explainable decisions; feedback loop; SUMO validation; and KPIs such as waiting time, queue length, throughput, stops, fuel/idling and estimated emissions.
