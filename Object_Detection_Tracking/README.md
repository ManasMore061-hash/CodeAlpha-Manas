# Real-Time Object Detection & Tracking System

A modular, production-grade computer vision system combining YOLOv8 (for real-time object detection) and a custom centroid tracking algorithm to track unique object IDs across video frames.

---

## Features
- **YOLOv8 Detection Integration**: Leverage Ultralytics state-of-the-art weights (auto-downloads `yolov8n.pt`).
- **Centroid Object Tracking**: Real-time Euclidean distance association, handles registrations, missing frames, and track deletions.
- **Dynamic Dashboard overlay**: Futuristic bounding boxes, active tracking IDs, running FPS calculation, and live telemetry log.
- **Flexible Data Source Ingestion**: Configurable input sources supporting standard webcams (`0`) and MP4/AVI files.
- **Automatic Output Recording**: Encodes and saves annotated output streams to MP4 videos.

---

## Folder Structure
```text
Object_Detection_Tracking/
│
├── models/
│   └── yolov8n.pt             # Pre-trained YOLOv8 weights (downloaded automatically)
│
├── outputs/
│   └── output.mp4             # Output encoded tracks (gitignored)
│
├── videos/
│   └── sample.mp4             # Directory for input video files
│
├── detector.py                # Wrapper around YOLOv8 inference
├── tracker.py                 # Centroid assignment logic
├── utils.py                   # FPS and dashboard overlay helpers
├── main.py                    # OpenCV stream orchestration
│
├── assets/                    # Folder for visual assets
├── tests/                     # Unit test suites
│
├── README.md                  # Project documentation
├── requirements.txt           # Project dependencies
└── .gitignore                 # Git ignore pattern
```

---

## Installation Steps
1. Navigate to the project directory:
   ```bash
   cd Object_Detection_Tracking
   ```
2. Setup virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: .\venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

---

## Usage Instructions
Run the main script using python:

```bash
# Run using default webcam (ID 0)
python main.py --source 0

# Run with a video file
python main.py --source videos/your_video.mp4

# Run with specific YOLO class filtering (e.g. only track class 0: person)
python main.py --source 0 --classes 0

# Run headless (no window rendering, saves output to outputs/output.mp4)
python main.py --source videos/your_video.mp4 --no-show
```

Press **`q`** in the window display to stop tracking.

---

## Screenshots Section
*(Add screenshots showing the tracking panel dashboard, bounding box annotations, and centroid logs)*

---

## Future Improvements
1. **SORT / DeepSORT Upgrade**: Integrate Kalman Filters and deep appearance descriptors to handle complex occlusions.
2. **Zone Counting**: Implement virtual tripwires and region-of-interest (ROI) entrance/exit counters.
3. **GPU Acceleration**: Configure TensorRT or ONNX Runtime execution provider for lower latency.
