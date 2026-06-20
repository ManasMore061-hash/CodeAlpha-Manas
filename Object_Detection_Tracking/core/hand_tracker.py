import cv2
import os
import urllib.request
from typing import List, Dict, Any, Tuple

class HandDetector:
    """
    Integrates the modern MediaPipe Tasks API to detect and trace hand joints,
    landmarks, and count extended fingers.
    """
    def __init__(self, max_num_hands: int = 2, min_detection_confidence: float = 0.5) -> None:
        # Determine path to the tasks folder
        project_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        models_dir = os.path.join(project_dir, "models")
        os.makedirs(models_dir, exist_ok=True)
        task_path = os.path.join(models_dir, "hand_landmarker.task")
        
        # Download task model file if missing
        if not os.path.exists(task_path):
            url = "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"
            urllib.request.urlretrieve(url, task_path)
            
        from mediapipe.tasks import python
        from mediapipe.tasks.python import vision
        
        base_options = python.BaseOptions(model_asset_path=task_path)
        options = vision.HandLandmarkerOptions(
            base_options=base_options,
            num_hands=max_num_hands,
            min_hand_detection_confidence=min_detection_confidence,
            min_hand_presence_confidence=min_detection_confidence,
            min_tracking_confidence=min_detection_confidence
        )
        self.detector = vision.HandLandmarker.create_from_options(options)

    def find_hands(self, frame: Any, draw: bool = True) -> Tuple[Any, List[Dict[str, Any]]]:
        import mediapipe as mp
        # Convert BGR to RGB for processing
        img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=img_rgb)
        
        # Inferences
        result = self.detector.detect(mp_image)
        
        hands_data = []
        h, w, c = frame.shape
        
        if result.hand_landmarks:
            for hand_idx, (hand_lms, handedness) in enumerate(zip(result.hand_landmarks, result.handedness)):
                # Convert normalized landmarks to pixel coordinates
                landmarks = []
                for lm in hand_lms:
                    cx, cy = int(lm.x * w), int(lm.y * h)
                    landmarks.append((cx, cy))
                
                # Draw skeleton
                if draw:
                    # Hand connection lines (cyberpunk styling)
                    connections = [
                        (0, 1), (1, 2), (2, 3), (3, 4),
                        (0, 5), (5, 6), (6, 7), (7, 8),
                        (0, 9), (9, 10), (10, 11), (11, 12),
                        (0, 13), (13, 14), (14, 15), (15, 16),
                        (0, 17), (17, 18), (18, 19), (19, 20),
                        (5, 9), (9, 13), (13, 17)
                    ]
                    # Draw connecting lines (neon purple)
                    for start, end in connections:
                        cv2.line(frame, landmarks[start], landmarks[end], (112, 0, 255), 2)
                    # Draw joints (neon cyan)
                    for lm_px in landmarks:
                        cv2.circle(frame, lm_px, 4, (0, 240, 255), -1)

                # Count fingers up
                fingers = []
                label = handedness[0].category_name  # "Left" or "Right"
                
                # Thumb
                if label == "Right":
                    fingers.append(1 if landmarks[4][0] < landmarks[3][0] else 0)
                else:
                    fingers.append(1 if landmarks[4][0] > landmarks[3][0] else 0)
                
                # Index, Middle, Ring, Pinky
                tip_ids = [8, 12, 16, 20]
                for tip in tip_ids:
                    if landmarks[tip][1] < landmarks[tip - 2][1]:
                        fingers.append(1)
                    else:
                        fingers.append(0)
                
                hands_data.append({
                    "index": hand_idx,
                    "label": label,
                    "score": handedness[0].score,
                    "landmarks": landmarks,
                    "fingers_up": sum(fingers),
                    "finger_states": fingers
                })
                
        return frame, hands_data
