import streamlit as st
from typing import Dict, Any, List

def render_sidebar() -> Dict[str, Any]:
    """
    Renders the dashboard control sidebar. Returns selected configs.
    """
    st.sidebar.markdown("""
        <div style="text-align: center; padding: 0.5rem 0 1rem 0;">
            <h2 style="color: #00f0ff; margin-bottom: 0;">🌐 Surveillance Config</h2>
            <small style="color: #a0a0c0;">AI Monitoring Settings</small>
        </div>
    """, unsafe_allow_html=True)

    configs: Dict[str, Any] = {}

    # 1. Ingestion Source Selector
    st.sidebar.subheader("📹 Ingestion Stream Source")
    source_type = st.sidebar.selectbox(
        "Source Ingestion",
        options=["Webcam", "Video File Upload", "RTSP / IP Camera Stream"],
        index=0
    )
    configs["source_type"] = source_type
    
    if source_type == "Webcam":
        configs["source"] = st.sidebar.number_input("Webcam Index", min_value=0, max_value=5, value=0, step=1)
    elif source_type == "Video File Upload":
        configs["source"] = st.sidebar.file_uploader("Upload MP4 / AVI Video", type=["mp4", "avi", "mov"])
    else:
        configs["source"] = st.sidebar.text_input("RTSP Stream URI", value="rtsp://")

    # 2. YOLO Model Selector
    st.sidebar.subheader("🧠 Model Architecture")
    model_opt = st.sidebar.selectbox(
        "Model Selection",
        options=["yolov8n.pt (Nano)", "yolov8s.pt (Small)", "yolov8m.pt (Medium)"],
        index=0,
        help="Nano: fastest, Small: balanced, Medium: most accurate but heavier."
    )
    # Parse actual file name
    configs["model_name"] = model_opt.split(" ")[0]

    # Model parameters
    st.sidebar.subheader("🎛️ Confidence Thresholds")
    configs["conf"] = st.sidebar.slider("Detector Confidence", min_value=0.10, max_value=1.00, value=0.25, step=0.05)
    configs["iou"] = st.sidebar.slider("IoU Threshold (NMS)", min_value=0.10, max_value=1.00, value=0.45, step=0.05)

    # 3. Class Filters
    st.sidebar.subheader("🏷️ Class Filtering")
    class_map = {
        "Person (0)": 0,
        "Bicycle (1)": 1,
        "Car (2)": 2,
        "Motorcycle (3)": 3,
        "Bus (5)": 5,
        "Truck (7)": 7
    }
    selected_classes = []
    for label, idx in class_map.items():
        if st.sidebar.checkbox(label, value=True):
            selected_classes.append(idx)
    configs["classes"] = selected_classes if selected_classes else None

    # 4. Virtual Overlays & Zones
    st.sidebar.subheader("📏 Virtual Lines & Zones")
    configs["enable_line"] = st.sidebar.checkbox("Enable Entry/Exit Line", value=True)
    configs["line_y"] = st.sidebar.slider("Line Y Position", min_value=50, max_value=800, value=300, step=10)
    
    configs["enable_zone"] = st.sidebar.checkbox("Enable Restricted Intrusion Zone", value=False)
    configs["zone_coords"] = (
        st.sidebar.slider("Zone X1", min_value=0, max_value=1000, value=100),
        st.sidebar.slider("Zone Y1", min_value=0, max_value=1000, value=100),
        st.sidebar.slider("Zone X2", min_value=0, max_value=1000, value=500),
        st.sidebar.slider("Zone Y2", min_value=0, max_value=1000, value=500)
    )

    # 5. Visual Toggles
    st.sidebar.subheader("👁️ Visualization Options")
    configs["enable_heatmap"] = st.sidebar.checkbox("Draw Movement Heatmap", value=False)
    configs["enable_trajectory"] = st.sidebar.checkbox("Draw Trajectory Lines", value=True)

    # 6. Hand Tracking Settings
    st.sidebar.subheader("🖐️ Hand Tracking Mode")
    configs["enable_hands"] = st.sidebar.checkbox("Enable Hand Tracking", value=False, help="Real-time hand skeleton landmark tracing and finger counting.")
    configs["max_hands"] = st.sidebar.slider("Max Hands to Track", min_value=1, max_value=4, value=2, step=1)

    return configs
