# Feature map from Team Rudra PDF → prototype

| PDF capability | Prototype implementation |
|---|---|
| CCTV + CV | Optional `vision/yolo_adapter.py`; default simulator for offline live demo |
| Vehicle count/type/speed | Mixed traffic simulator and live matrix |
| Queue length + density | Simulated per approach, visualized in dashboard |
| Arrival rate + waiting time | Simulated state; optimizer input |
| Predict next 5–10 min demand | 5-step graph-aware ML forecast |
| Queue build-up / hotspot | Forecast + density heatmap |
| Green-time allocation | PDF timing bands and adaptive pressure score |
| Lane/approach prioritization | Per-approach score and explainable reason |
| Emergency priority | Ambulance/fire injection + route + green corridor |
| Conflict-free / safety | 10–60 s clamp plus visual phase clearance concept |
| Fail-safe | Bounded controller; no hardware actuation; SUMO adapter is separate |
| Feedback loop | Rolling history and KPI collection |
| Live dashboard + alerts | Streamlit dashboard + event log |
| SUMO digital twin | `sumo/runner.py` TraCI adapter |
| Validation metrics | waiting time, queue, throughput, stops, idling, estimated emissions |

## Important boundary

The PDF lists YOLO/OpenCV, historical + real-time data, predictive demand, emergency priority, explainability, feedback and SUMO. The default Python prototype adds a lightweight graph-aware ML implementation for forecasting because shipping a large trained ST-GNN would make the student demo harder to run.
