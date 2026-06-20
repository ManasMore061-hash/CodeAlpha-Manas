import cv2
import numpy as np
from typing import Dict, Any, Tuple, Optional, List

def draw_video_overlays(
    frame: np.ndarray,
    tracked_objects: Dict[int, Dict[str, Any]],
    line_y: Optional[int],
    intrusion_zone: Optional[Tuple[int, int, int, int]],
    enable_trajectory: bool = True,
    enable_line: bool = True,
    enable_zone: bool = True,
    hands_data: Optional[List[Dict[str, Any]]] = None
) -> None:
    """
    Annotates the frame with bounding boxes, tracking labels, trajectories, restricted zones,
    and counting thresholds.
    """
    height, width = frame.shape[:2]
    font = cv2.FONT_HERSHEY_SIMPLEX

    # 1. Draw Restricted Zone Polygon
    if enable_zone and intrusion_zone is not None:
        zx1, zy1, zx2, zy2 = intrusion_zone
        # Draw translucent red background overlay
        overlay = frame.copy()
        cv2.rectangle(overlay, (zx1, zy1), (zx2, zy2), (0, 0, 255), -1)
        cv2.addWeighted(overlay, 0.15, frame, 0.85, 0, frame)
        # Draw outer dashed border
        cv2.rectangle(frame, (zx1, zy1), (zx2, zy2), (0, 0, 255), 2)
        cv2.putText(frame, "RESTRICTED INTRUSION ZONE", (zx1 + 10, zy1 - 8), font, 0.45, (0, 0, 255), 1, cv2.LINE_AA)

    # 2. Draw Entry/Exit Counting Line
    if enable_line and line_y is not None:
        # Draw dotted line (simulated via dashes)
        cv2.line(frame, (10, line_y), (width - 10, line_y), (0, 240, 255), 2)
        cv2.putText(frame, "COUNTING LINE GATE", (20, line_y - 8), font, 0.45, (0, 240, 255), 1, cv2.LINE_AA)

    # 3. Draw Tracked Objects
    for object_id, obj in tracked_objects.items():
        x1, y1, x2, y2 = obj["bbox"]
        class_name = obj["class_name"]
        conf = obj["confidence"]
        is_intruding = obj.get("is_intruding", False)

        # Select color based on intrusion state vs ID
        if is_intruding:
            box_color = (0, 0, 255)  # Glowing Red for Intrusion
        else:
            # Color cycling
            idx = object_id % 3
            if idx == 0:
                box_color = (255, 240, 0)   # Cyan
            elif idx == 1:
                box_color = (127, 255, 0)   # Neon Green
            else:
                box_color = (255, 105, 180) # Hot Pink

        # Outer Rectangle
        cv2.rectangle(frame, (x1, y1), (x2, y2), box_color, 2)
        
        # Draw small inner corners for a tech/HUD aesthetic
        length = 12
        cv2.line(frame, (x1, y1), (x1 + length, y1), box_color, 4)
        cv2.line(frame, (x1, y1), (x1, y1 + length), box_color, 4)
        cv2.line(frame, (x2, y1), (x2 - length, y1), box_color, 4)
        cv2.line(frame, (x2, y1), (x2, y1 + length), box_color, 4)
        cv2.line(frame, (x1, y2), (x1 + length, y2), box_color, 4)
        cv2.line(frame, (x1, y2), (x1, y2 - length), box_color, 4)
        cv2.line(frame, (x2, y2), (x2 - length, y2), box_color, 4)
        cv2.line(frame, (x2, y2), (x2, y2 - length), box_color, 4)

        # Draw label bubble
        label = f"{class_name} #{object_id} ({conf:.2f})"
        (text_w, text_h), baseline = cv2.getTextSize(label, font, 0.4, 1)
        tag_y1 = max(y1 - text_h - 8, 0)
        cv2.rectangle(frame, (x1, tag_y1), (x1 + text_w + 10, y1), box_color, -1)
        # Write text
        cv2.putText(frame, label, (x1 + 5, y1 - 5), font, 0.4, (0, 0, 0), 1, cv2.LINE_AA)

        # 4. Draw Trajectory trail
        if enable_trajectory and "trajectory" in obj:
            traj = obj["trajectory"]
            if len(traj) > 1:
                # Draw lines connecting trailing dots
                for j in range(1, len(traj)):
                    thickness = int(np.sqrt(30 / float(len(traj) - j)) * 1.5)
                    thickness = max(1, min(thickness, 4))
                    cv2.line(frame, traj[j - 1], traj[j], box_color, thickness)
                    # Small circle at centroid
                    if j == len(traj) - 1:
                        cv2.circle(frame, traj[j], 4, box_color, -1)

    # 5. Draw Hand Tracking Telemetry Overlays
    if hands_data:
        for hand in hands_data:
            landmarks = hand["landmarks"]
            if not landmarks:
                continue
            
            # Position text relative to the wrist (landmark 0)
            wrist = landmarks[0]
            label = hand["label"]
            fingers_up = hand["fingers_up"]
            
            text_pos = (wrist[0] - 25, max(wrist[1] - 40, 20))
            info_str = f"{label} Hand ({fingers_up} Fingers)"
            
            # Glowing cyan text with outline/shadow for visibility
            cv2.putText(frame, info_str, text_pos, font, 0.5, (0, 0, 0), 3, cv2.LINE_AA)
            cv2.putText(frame, info_str, text_pos, font, 0.5, (0, 240, 255), 1, cv2.LINE_AA)
