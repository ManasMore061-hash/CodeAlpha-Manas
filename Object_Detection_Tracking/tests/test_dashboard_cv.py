import unittest
import numpy as np
from core.tracker import EnhancedTracker
from core.heatmap import HeatmapAccumulator
from core.performance import PerformanceMonitor

class TestDashboardCV(unittest.TestCase):
    def setUp(self) -> None:
        self.tracker = EnhancedTracker(max_disappeared=5, max_distance=200)
        self.heatmap = HeatmapAccumulator()
        self.monitor = PerformanceMonitor()

    def test_line_crossing(self) -> None:
        # 1. Register object above the line (y=200)
        self.tracker.update(
            rects=[{"bbox": [100, 150, 120, 170], "confidence": 0.9, "class_name": "person"}],
            counting_line_y=200
        )
        # Verify registered
        self.assertIn(0, self.tracker.objects)
        self.assertEqual(self.tracker.exit_count, 0)
        
        # 2. Next frame: Move object below the line (y=250)
        tracked, events = self.tracker.update(
            rects=[{"bbox": [100, 240, 120, 260], "confidence": 0.9, "class_name": "person"}],
            counting_line_y=200
        )
        
        # Verify Exit Event registered
        self.assertEqual(self.tracker.exit_count, 1)
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0]["type"], "Exit")

    def test_zone_intrusion(self) -> None:
        # Restricted Zone bounding coordinates: (100, 100, 300, 300)
        zone = (100, 100, 300, 300)
        
        # 1. Detect object outside the zone (centroid = 50, 50)
        tracked, events = self.tracker.update(
            rects=[{"bbox": [40, 40, 60, 60], "confidence": 0.9, "class_name": "car"}],
            intrusion_zone=zone
        )
        self.assertFalse(tracked[0]["is_intruding"])

        # 2. Detect object inside the zone (centroid = 150, 150)
        tracked, events = self.tracker.update(
            rects=[{"bbox": [140, 140, 160, 160], "confidence": 0.9, "class_name": "car"}],
            intrusion_zone=zone
        )
        self.assertTrue(tracked[0]["is_intruding"])
        # Check intrusion alert is raised
        intrusion_alerts = [ev for ev in events if ev["type"] == "Intrusion"]
        self.assertEqual(len(intrusion_alerts), 1)

    def test_heatmap_accumulator(self) -> None:
        shape = (480, 640)
        # Mock active objects
        mock_objects = {
            0: {"centroid": (150, 150), "class_name": "person"}
        }
        
        # Update heatmap
        self.heatmap.update(shape, mock_objects)
        
        # Verify heatmap matrix is initialized and value near (150, 150) is greater than 0
        self.assertIsNotNone(self.heatmap.heatmap_matrix)
        self.assertEqual(self.heatmap.heatmap_matrix.shape, shape)
        self.assertGreater(self.heatmap.heatmap_matrix[150, 150], 0.0)

    def test_performance_monitor(self) -> None:
        usage = self.monitor.get_system_usage()
        self.assertIn("cpu_percent", usage)
        self.assertIn("ram_percent", usage)
        self.assertIn("gpu_available", usage)
        self.assertTrue(isinstance(usage["cpu_percent"], (float, int)))

if __name__ == "__main__":
    unittest.main()
