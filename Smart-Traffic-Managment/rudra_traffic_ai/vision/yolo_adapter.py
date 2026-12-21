import os

class YOLOTrafficAdapter:
    """Optional camera adapter.

    Uses Ultralytics YOLO when installed. No model weights are bundled.
    Supply a compatible model path through the UI or YOLO_MODEL_PATH env var.
    """
    def __init__(self, model_path=None):
        self.model_path=model_path or os.getenv('YOLO_MODEL_PATH','')
        self.model=None
        self.error=None
        try:
            from ultralytics import YOLO
            if self.model_path:
                self.model=YOLO(self.model_path)
        except Exception as e:
            self.error=str(e)

    def ready(self): return self.model is not None

    def process(self, frame):
        if not self.model: raise RuntimeError('YOLO adapter not ready. Install ultralytics and provide YOLO_MODEL_PATH/model path.')
        result=self.model.track(frame, persist=True, tracker='botsort.yaml', verbose=False)[0]
        detections=[]
        names=result.names
        boxes=result.boxes
        if boxes is None: return detections
        for i in range(len(boxes)):
            cls=int(boxes.cls[i].item()); conf=float(boxes.conf[i].item()); xyxy=boxes.xyxy[i].tolist()
            tid=int(boxes.id[i].item()) if boxes.id is not None else -1
            detections.append({'class':names.get(cls,str(cls)),'confidence':conf,'bbox':xyxy,'track_id':tid})
        return detections
