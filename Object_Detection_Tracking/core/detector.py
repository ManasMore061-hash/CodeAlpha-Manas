import os
from typing import List, Dict, Any, Union, Optional
import numpy as np
import torch
from ultralytics import YOLO

class YoloDetector:
    """
    Handles loading YOLOv8 models and running object detection inferences.
    Supports dynamic model switching.
    """
    def __init__(self, model_name: str = "yolov8n.pt", device: Optional[str] = None) -> None:
        self.models_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "models")
        os.makedirs(self.models_dir, exist_ok=True)
        
        # Select device automatically if not specified
        if device is None:
            self.device = "cuda" if torch.cuda.is_available() else "cpu"
        else:
            self.device = device
            
        self.current_model_name = model_name
        self.model = self._load_model(model_name)

    def _load_model(self, model_name: str) -> YOLO:
        """
        Loads the YOLOv8 model from the models directory.
        """
        model_path = os.path.join(self.models_dir, model_name)
        # Load (will trigger download internally to models_dir if missing)
        return YOLO(model_path)

    def switch_model(self, model_name: str) -> None:
        """
        Switches the active YOLOv8 model weights.
        """
        if model_name != self.current_model_name:
            self.model = self._load_model(model_name)
            self.current_model_name = model_name

    def detect(
        self, 
        frame: np.ndarray, 
        conf_threshold: float = 0.25, 
        iou_threshold: float = 0.45,
        classes: Optional[List[int]] = None
    ) -> List[Dict[str, Any]]:
        """
        Runs object detection on the frame.
        """
        results = self.model.predict(
            source=frame,
            conf=conf_threshold,
            iou=iou_threshold,
            device=self.device,
            classes=classes,
            verbose=False
        )

        detections: List[Dict[str, Any]] = []
        if not results:
            return detections

        result = results[0]
        boxes = result.boxes
        
        for box in boxes:
            xyxy = box.xyxy[0].cpu().numpy().tolist()
            conf = float(box.conf[0].cpu().numpy())
            cls_id = int(box.cls[0].cpu().numpy())
            cls_name = self.model.names[cls_id]
            
            detections.append({
                "bbox": [int(val) for val in xyxy],
                "confidence": conf,
                "class_id": cls_id,
                "class_name": cls_name
            })
            
        return detections
