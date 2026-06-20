import time
import pandas as pd
import numpy as np
from typing import Dict, Any, List

class AnalyticsTracker:
    """
    Accumulates real-time system metrics, class counts, and historical tracking statistics.
    """
    def __init__(self) -> None:
        self.session_start_time = time.time()
        self.total_unique_ids = 0
        self.tracked_id_set = set()
        
        # Class metrics
        self.class_current_counts: Dict[str, int] = {}
        self.class_session_counts: Dict[str, int] = {}
        
        # History logs for plotting
        self.timeline_history: List[Dict[str, Any]] = []

    def update(self, tracked_objects: Dict[int, Dict[str, Any]], latency_ms: float) -> None:
        """
        Updates statistics counts based on the currently active tracked objects.
        """
        self.class_current_counts = {}
        
        # Record tracking IDs
        for object_id, obj in tracked_objects.items():
            cls = obj["class_name"]
            
            # Update current frame count
            self.class_current_counts[cls] = self.class_current_counts.get(cls, 0) + 1
            
            # Register unique ID for the session
            if object_id not in self.tracked_id_set:
                self.tracked_id_set.add(object_id)
                self.total_unique_ids += 1
                # Increment total occurrences for this category in the session
                self.class_session_counts[cls] = self.class_session_counts.get(cls, 0) + 1

        # Calculate average confidence
        confidences = [obj["confidence"] for obj in tracked_objects.values()]
        avg_conf = float(np.mean(confidences)) if confidences else 0.0

        # Log timeline record
        elapsed = time.time() - self.session_start_time
        record = {
            "timestamp_sec": elapsed,
            "active_tracks": len(tracked_objects),
            "latency_ms": latency_ms,
            "avg_confidence": avg_conf,
            "person": self.class_current_counts.get("person", 0),
            "car": self.class_current_counts.get("car", 0),
            "motorcycle": self.class_current_counts.get("motorcycle", 0),
            "bus": self.class_current_counts.get("bus", 0),
            "truck": self.class_current_counts.get("truck", 0),
            "bicycle": self.class_current_counts.get("bicycle", 0)
        }
        self.timeline_history.append(record)
        
        # Cap log history to prevent memory leaks (e.g. max 500 records)
        if len(self.timeline_history) > 500:
            self.timeline_history.pop(0)

    def get_history_df(self) -> pd.DataFrame:
        """
        Converts timeline history to a Pandas DataFrame.
        """
        if not self.timeline_history:
            return pd.DataFrame(columns=["timestamp_sec", "active_tracks", "latency_ms", "avg_confidence"])
        return pd.DataFrame(self.timeline_history)
