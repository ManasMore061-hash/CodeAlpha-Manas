import cv2
import numpy as np
from typing import Tuple, Dict, Any

class HeatmapAccumulator:
    """
    Accumulates object visitation locations to generate real-time spatial heatmaps.
    """
    def __init__(self, decay_rate: float = 0.995) -> None:
        self.decay_rate = decay_rate
        self.heatmap_matrix = None

    def update(self, shape: Tuple[int, int], tracked_objects: Dict[int, Dict[str, Any]]) -> None:
        """
        Increments cell values around tracked object centroids and decays older trails.
        """
        height, width = shape[:2]
        
        # Initialize heatmap matrix if empty or resized
        if self.heatmap_matrix is None or self.heatmap_matrix.shape != (height, width):
            self.heatmap_matrix = np.zeros((height, width), dtype=np.float32)

        # Decay historical values
        self.heatmap_matrix *= self.decay_rate

        # Accumulate current centroids
        for obj in tracked_objects.values():
            cx, cy = obj["centroid"]
            # Draw a blurred coordinate splash onto the matrix
            if 0 <= cx < width and 0 <= cy < height:
                cv2.circle(self.heatmap_matrix, (cx, cy), 15, 1.0, -1)

    def apply_overlay(self, frame: np.ndarray, alpha: float = 0.5) -> np.ndarray:
        """
        Blends a colormap density matrix with the input frame.
        """
        if self.heatmap_matrix is None:
            return frame

        # Blur the heatmap matrix to smooth out splashes
        smoothed = cv2.GaussianBlur(self.heatmap_matrix, (25, 25), 0)
        
        # Normalize to 0-255 scale
        norm_map = np.clip(smoothed * 255.0, 0, 255).astype(np.uint8)
        
        # Apply Jet ColorMap
        colored_heatmap = cv2.applyColorMap(norm_map, cv2.COLORMAP_JET)
        
        # Blend colored colormap overlay with BGR frame
        blended_frame = cv2.addWeighted(colored_heatmap, alpha, frame, 1.0 - alpha, 0)
        
        # Only overlay where heatmap values are active
        mask = norm_map > 5
        output = frame.copy()
        output[mask] = blended_frame[mask]
        
        return output
