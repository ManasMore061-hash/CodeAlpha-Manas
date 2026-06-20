import streamlit as st
import cv2
import time
import os
import pandas as pd
from typing import Optional, Union, Dict, Any

# Configure Page
st.set_page_config(
    page_title="CodeAlpha Surveillance Command Center",
    page_icon="🛰️",
    layout="wide",
    initial_sidebar_state="expanded"
)

from core.detector import YoloDetector
from core.tracker import EnhancedTracker
from core.heatmap import HeatmapAccumulator
from core.analytics import AnalyticsTracker
from core.logger import SystemEventLogger
from core.performance import PerformanceMonitor
from core.hand_tracker import HandDetector

from ui.styles import inject_dashboard_styles
from ui.sidebar import render_sidebar
from ui.cards import render_all_kpis
from ui.dashboard import render_top_header, render_event_log, render_hw_hud
from ui.video_panel import draw_video_overlays
from ui.charts import render_analytics_charts

# 1. Initialize session variables
if "stream_active" not in st.session_state:
    st.session_state.stream_active = False

# Inject premium dark futuristic styles
inject_dashboard_styles()

# 2. Render sidebar configurations
configs = render_sidebar()

# Initialize core services in cache for speed
@st.cache_resource
def get_detector(model_name: str) -> YoloDetector:
    return YoloDetector(model_name=model_name)

@st.cache_resource
def get_hand_detector(max_hands: int) -> HandDetector:
    return HandDetector(max_num_hands=max_hands)

detector = get_detector(configs["model_name"])
# Handle dynamic switching of model
detector.switch_model(configs["model_name"])

hand_detector = get_hand_detector(configs["max_hands"])

tracker = EnhancedTracker()
heatmap = HeatmapAccumulator()
analytics = AnalyticsTracker()
event_logger = SystemEventLogger()
perf_monitor = PerformanceMonitor()

# Render command bar title
render_top_header(configs["model_name"], st.session_state.stream_active)

# Grid layout: Stream panel (left) vs Live stats (right)
col_left, col_right = st.columns([0.65, 0.35])

with col_left:
    st.markdown("### 🎥 Live Camera / Video Stream")
    
    # Ingestion Source Handling
    video_source: Optional[Union[int, str]] = None
    if configs["source_type"] == "Webcam":
        video_source = int(configs["source"])
    elif configs["source_type"] == "Video File Upload":
        uploaded = configs["source"]
        if uploaded is not None:
            # Save temporary file to read via OpenCV
            temp_path = os.path.join("videos", f"temp_{uploaded.name}")
            os.makedirs("videos", exist_ok=True)
            with open(temp_path, "wb") as f:
                f.write(uploaded.getbuffer())
            video_source = temp_path
    else:
        video_source = configs["source"]

    # Stream trigger controls
    btn_col1, btn_col2 = st.columns(2)
    with btn_col1:
        if st.button("▶️ Start Stream", use_container_width=True):
            st.session_state.stream_active = True
    with btn_col2:
        if st.button("⏹️ Stop Stream", use_container_width=True):
            st.session_state.stream_active = False

    # Image frame placeholder
    frame_placeholder = st.empty()

with col_right:
    # Live Incident Panel
    event_log_placeholder = st.empty()
    event_log_placeholder.markdown(
        """
        ### 📋 Security Live Incident Log
        *Stream idle. Start the stream to capture events.*
        """
    )

st.markdown("---")
# Bottom dashboard graphs
kpis_placeholder = st.empty()
charts_placeholder = st.empty()
hw_hud_placeholder = st.empty()

# 3. Stream Loop Execution
if st.session_state.stream_active and video_source is not None:
    cap = cv2.VideoCapture(video_source)
    
    if not cap.isOpened():
        st.error(f"Error: Unable to connect to source index/path: {video_source}")
        st.session_state.stream_active = False
    else:
        # Get dimensions for heatmap or zone bounds scaling
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        
        # Scaling limits
        line_y_coord = int(configs["line_y"])
        zone_bounds = configs["zone_coords"] if configs["enable_zone"] else None

        prev_time = time.time()
        frame_idx = 0
        
        while cap.isOpened() and st.session_state.stream_active:
            ret, frame = cap.read()
            if not ret:
                st.warning("Video stream ended or no frames received.")
                break
            
            frame_idx += 1

            # Process frame
            start_infer = time.time()
            
            # Detect
            detections = detector.detect(
                frame=frame,
                conf_threshold=configs["conf"],
                iou_threshold=configs["iou"],
                classes=configs["classes"]
            )
            
            # Track
            tracked_objects, new_events = tracker.update(
                rects=detections,
                counting_line_y=line_y_coord if configs["enable_line"] else None,
                intrusion_zone=zone_bounds if configs["enable_zone"] else None
            )

            # Log events
            has_new_events = False
            for ev in new_events:
                event_logger.log_event(ev["type"], ev["message"])
                has_new_events = True

            # Hand Landmark Tracking
            hands_data = []
            if configs["enable_hands"]:
                frame, hands_data = hand_detector.find_hands(frame, draw=True)

            # Heatmap updates
            if configs["enable_heatmap"]:
                heatmap.update(frame.shape, tracked_objects)
                frame = heatmap.apply_overlay(frame, alpha=0.45)

            # Draw standard overlays (boxes, trails, hands)
            draw_video_overlays(
                frame=frame,
                tracked_objects=tracked_objects,
                line_y=line_y_coord if configs["enable_line"] else None,
                intrusion_zone=zone_bounds if configs["enable_zone"] else None,
                enable_trajectory=configs["enable_trajectory"],
                enable_line=configs["enable_line"],
                enable_zone=configs["enable_zone"],
                hands_data=hands_data
            )

            # Performance telemetry
            curr_time = time.time()
            latency_ms = (curr_time - start_infer) * 1000.0
            fps = 1.0 / (curr_time - prev_time) if (curr_time - prev_time) > 0 else 0.0
            prev_time = curr_time

            # Update stats
            analytics.update(tracked_objects, latency_ms)

            # Render annotated frame
            # Convert BGR to RGB for streamlit
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            frame_placeholder.image(rgb_frame, channels="RGB", use_container_width=True)

            # Render incident list only when new incidents occur
            if has_new_events or frame_idx == 1:
                with event_log_placeholder.container():
                    render_event_log(event_logger.events)

            # Render KPI counters above charts dynamically
            with kpis_placeholder.container():
                render_all_kpis(
                    active_count=len(tracked_objects),
                    session_count=analytics.total_unique_ids,
                    fps=fps,
                    avg_latency=latency_ms,
                    system_metrics=perf_monitor.get_system_usage(),
                    hands_count=len(hands_data) if configs["enable_hands"] else 0
                )
                st.markdown("---")

            # Brief sleep to allow thread scheduling in Streamlit
            time.sleep(0.01)

        cap.release()
        st.session_state.stream_active = False
        st.rerun()

# 4. Idle/Stop state UI displays
if not st.session_state.stream_active:
    with charts_placeholder.container():
        # Render dynamic analytics charts if we have session history
        history_df = analytics.get_history_df()
        if not history_df.empty:
            render_analytics_charts(history_df, analytics.class_session_counts)
            st.markdown("---")
        else:
            # Otherwise render default standby notice
            st.info("System is currently in standby mode. Select your ingestion video source and click 'Start Stream' to activate tracking.")
        
        # Download summary reports
        logs_df = event_logger.get_events_dataframe()
        if not logs_df.empty:
            st.markdown("### 📥 Export Session Reports")
            col1, col2 = st.columns(2)
            with col1:
                # Export event logs to CSV
                csv_data = logs_df.to_csv(index=False)
                st.download_button(
                    label="📥 Download CSV Incident Logs",
                    data=csv_data,
                    file_name="surveillance_incidents.csv",
                    mime="text/csv"
                )
            with col2:
                # Export system summary report
                report_md = f"""# Command Center Session Summary
                
                - **Session Unique Object Count:** {analytics.total_unique_ids} items
                - **Inference Model:** {configs['model_name']}
                - **Total Incidents Registered:** {len(logs_df)} events
                - **Restricted Zone Configuration:** {zone_bounds}
                """
                st.download_button(
                    label="📥 Download Markdown Summary",
                    data=report_md,
                    file_name="session_summary.md",
                    mime="text/markdown"
                )

    with hw_hud_placeholder.container():
        render_hw_hud(perf_monitor)
