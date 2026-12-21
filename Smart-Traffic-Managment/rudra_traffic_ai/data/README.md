# Data

The live dashboard generates synthetic traffic so the ZIP is runnable offline.
For real evaluation, replace the simulator with:

- CCTV/RTSP detections aggregated into JSON/CSV;
- traffic-signal phase telemetry;
- historical junction flow/speed series;
- optional loop/IR/ultrasonic presence data.

Recommended fields: timestamp, junction_id, approach, vehicle_type, count, avg_speed_kmh, queue_length, arrival_rate, waiting_time_s, emergency_flag.
