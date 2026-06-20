import numpy as np
from collections import OrderedDict
from typing import Dict, Any, List, Tuple, Optional
from scipy.optimize import linear_sum_assignment

VEHICLE_CLASSES = {"car", "truck", "bus", "motorcycle", "bicycle"}

def bbox_iou(boxA: List[int], boxB: List[int]) -> float:
    """
    Computes Intersection over Union (IoU) of two bounding boxes.
    Box format: [x1, y1, x2, y2]
    """
    xA = max(boxA[0], boxB[0])
    yA = max(boxA[1], boxB[1])
    xB = min(boxA[2], boxB[2])
    yB = min(boxA[3], boxB[3])
    
    interArea = max(0, xB - xA) * max(0, yB - yA)
    boxAArea = (boxA[2] - boxA[0]) * (boxA[3] - boxA[1])
    boxBArea = (boxB[2] - boxB[0]) * (boxB[3] - boxB[1])
    
    iou = interArea / float(boxAArea + boxBArea - interArea + 1e-6)
    return iou

def get_class_mismatch_penalty(c1: str, c2: str) -> float:
    """
    Returns mismatch penalty to prevent ID swapping across incompatible categories.
    """
    if c1 == c2:
        return 0.0
    if c1 in VEHICLE_CLASSES and c2 in VEHICLE_CLASSES:
        return 20.0  # Small penalty for vehicle subclass fluctuations (e.g. car <-> truck)
    return 99999.0   # Large penalty for incompatible classes (e.g. person <-> vehicle)

class EnhancedTracker:
    """
    Tracks centroids and bounding boxes using Scipy's Hungarian algorithm
    optimized with IoU costs and class compatibility.
    """
    def __init__(self, max_disappeared: int = 25, max_distance: int = 70) -> None:
        self.next_object_id = 0
        self.objects = OrderedDict()        # ID -> current centroid (x, y)
        self.bboxes = OrderedDict()         # ID -> current bbox [x1, y1, x2, y2]
        self.metadata = OrderedDict()       # ID -> { "class_name": str, "confidence": float }
        self.disappeared = OrderedDict()    # ID -> frame count disappeared
        
        # Portfolio Features
        self.trajectories = OrderedDict()   # ID -> list of past centroids [(x, y), ...]
        self.crossed_line_ids = set()       # Set of IDs that have crossed the counting line
        
        self.max_disappeared = max_disappeared
        self.max_distance = max_distance
        
        # Event counts
        self.entry_count = 0
        self.exit_count = 0
        
    def register(self, centroid: Tuple[int, int], bbox: List[int], class_name: str, confidence: float) -> None:
        object_id = self.next_object_id
        self.objects[object_id] = centroid
        self.bboxes[object_id] = bbox
        self.metadata[object_id] = {"class_name": class_name, "confidence": confidence}
        self.disappeared[object_id] = 0
        self.trajectories[object_id] = [centroid]
        self.next_object_id += 1

    def deregister(self, object_id: int) -> None:
        del self.objects[object_id]
        del self.bboxes[object_id]
        del self.metadata[object_id]
        del self.disappeared[object_id]
        del self.trajectories[object_id]
        self.crossed_line_ids.discard(object_id)

    def update(
        self, 
        rects: List[Dict[str, Any]], 
        counting_line_y: Optional[int] = None,
        intrusion_zone: Optional[Tuple[int, int, int, int]] = None  # (x1, y1, x2, y2)
    ) -> Tuple[Dict[int, Dict[str, Any]], List[Dict[str, Any]]]:
        """
        Updates trackers using optimal bipartite matching.
        """
        events: List[Dict[str, Any]] = []

        if len(rects) == 0:
            for object_id in list(self.disappeared.keys()):
                self.disappeared[object_id] += 1
                if self.disappeared[object_id] > self.max_disappeared:
                    self.deregister(object_id)
            return self.get_tracked_objects(intrusion_zone), events

        # Centroid extraction
        input_centroids = np.zeros((len(rects), 2), dtype="int")
        for i, detection in enumerate(rects):
            x1, y1, x2, y2 = detection["bbox"]
            input_centroids[i] = (int((x1 + x2) / 2.0), int((y1 + y2) / 2.0))

        if len(self.objects) == 0:
            for i, detection in enumerate(rects):
                self.register(input_centroids[i], detection["bbox"], detection["class_name"], detection["confidence"])
        else:
            object_ids = list(self.objects.keys())
            object_centroids = np.array(list(self.objects.values()))

            num_tracks = len(object_ids)
            num_dets = len(rects)
            
            # Construct Cost Matrix based on distance, IoU and class compatibility
            cost_matrix = np.zeros((num_tracks, num_dets), dtype="float32")
            for i in range(num_tracks):
                track_id = object_ids[i]
                track_centroid = np.array(self.objects[track_id])
                track_bbox = self.bboxes[track_id]
                track_class = self.metadata[track_id]["class_name"]
                
                for j in range(num_dets):
                    det_centroid = input_centroids[j]
                    det_bbox = rects[j]["bbox"]
                    det_class = rects[j]["class_name"]
                    
                    dist = np.linalg.norm(track_centroid - det_centroid)
                    iou = bbox_iou(track_bbox, det_bbox)
                    class_penalty = get_class_mismatch_penalty(track_class, det_class)
                    
                    # Cost = distance distance + (1 - IoU) * 40 + class mismatch penalty
                    cost_matrix[i, j] = dist + (1.0 - iou) * 40.0 + class_penalty

            # Solve the bipartite assignment problem using Hungarian algorithm
            row_ind, col_ind = linear_sum_assignment(cost_matrix)

            used_rows = set()
            used_cols = set()

            # Set a dynamic threshold: standard distance threshold plus some buffer for IoU costs
            match_threshold = self.max_distance + 30.0

            for row, col in zip(row_ind, col_ind):
                if cost_matrix[row, col] > match_threshold:
                    continue

                object_id = object_ids[row]
                old_centroid = self.objects[object_id]
                new_centroid = (int(input_centroids[col][0]), int(input_centroids[col][1]))
                
                # Update tracks
                self.objects[object_id] = new_centroid
                self.bboxes[object_id] = rects[col]["bbox"]
                self.metadata[object_id] = {
                    "class_name": rects[col]["class_name"],
                    "confidence": rects[col]["confidence"]
                }
                self.disappeared[object_id] = 0
                
                # Append trajectory history (max 30 frames)
                self.trajectories[object_id].append(new_centroid)
                if len(self.trajectories[object_id]) > 30:
                    self.trajectories[object_id].pop(0)

                # 1. Line Crossing Calculation (Entry / Exit counting)
                if counting_line_y is not None and object_id not in self.crossed_line_ids:
                    prev_y = old_centroid[1]
                    curr_y = new_centroid[1]
                    
                    # Cross downwards (Exit)
                    if prev_y <= counting_line_y < curr_y:
                        self.exit_count += 1
                        self.crossed_line_ids.add(object_id)
                        events.append({
                            "type": "Exit",
                            "message": f"{rects[col]['class_name']} #{object_id} crossed line (Exit)"
                        })
                    # Cross upwards (Entry)
                    elif prev_y >= counting_line_y > curr_y:
                        self.entry_count += 1
                        self.crossed_line_ids.add(object_id)
                        events.append({
                            "type": "Entry",
                            "message": f"{rects[col]['class_name']} #{object_id} crossed line (Entry)"
                        })

                # 2. Zone Intrusion Check
                if intrusion_zone is not None:
                    zx1, zy1, zx2, zy2 = intrusion_zone
                    cx, cy = new_centroid
                    if zx1 <= cx <= zx2 and zy1 <= cy <= zy2:
                        events.append({
                            "type": "Intrusion",
                            "message": f"⚠️ INTRUSION: {rects[col]['class_name']} #{object_id} entered Restricted Zone!"
                        })

                used_rows.add(row)
                used_cols.add(col)

            # Check for lost tracks or new registrations
            unused_rows = set(range(0, num_tracks)).difference(used_rows)
            unused_cols = set(range(0, num_dets)).difference(used_cols)

            for row in unused_rows:
                object_id = object_ids[row]
                self.disappeared[object_id] += 1
                if self.disappeared[object_id] > self.max_disappeared:
                    self.deregister(object_id)

            for col in unused_cols:
                self.register(input_centroids[col], rects[col]["bbox"], rects[col]["class_name"], rects[col]["confidence"])
                events.append({
                    "type": "Register",
                    "message": f"Detected: New {rects[col]['class_name']} registered (ID {self.next_object_id - 1})"
                })

        return self.get_tracked_objects(intrusion_zone), events

    def get_tracked_objects(self, intrusion_zone: Optional[Tuple[int, int, int, int]] = None) -> Dict[int, Dict[str, Any]]:
        tracked = {}
        for object_id in self.objects.keys():
            cx, cy = self.objects[object_id]
            is_intruding = False
            if intrusion_zone is not None:
                zx1, zy1, zx2, zy2 = intrusion_zone
                is_intruding = (zx1 <= cx <= zx2 and zy1 <= cy <= zy2)

            tracked[object_id] = {
                "bbox": self.bboxes[object_id],
                "centroid": (cx, cy),
                "class_name": self.metadata[object_id]["class_name"],
                "confidence": self.metadata[object_id]["confidence"],
                "trajectory": self.trajectories[object_id],
                "is_intruding": is_intruding
            }
        return tracked
