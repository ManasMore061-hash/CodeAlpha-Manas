import streamlit as st
import pandas as pd
import plotly.express as px
from typing import Dict

def render_analytics_charts(history_df: pd.DataFrame, session_counts: Dict[str, int]) -> None:
    """
    Renders analytics visualizations.
    """
    st.markdown("### 📊 Live Analytics Visualizations")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Target Detection Timeline")
        if not history_df.empty and len(history_df) > 1:
            # Multi-line plot tracking counts and latency
            fig_line = px.line(
                history_df,
                x="timestamp_sec",
                y=["active_tracks", "latency_ms"],
                title="Active Trackers vs. Inference Latency",
                labels={"value": "Metrics", "timestamp_sec": "Elapsed (sec)"},
                color_discrete_sequence=["#00f0ff", "#7000ff"]
            )
            fig_line.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font_color="#e2e8f0"
            )
            st.plotly_chart(fig_line, use_container_width=True, key="detection_timeline_chart")
        else:
            st.caption("Awaiting stream data timeline...")

    with col2:
        st.subheader("Session Class Distribution")
        if session_counts:
            # Pie chart of cumulative classes
            classes_df = pd.DataFrame(list(session_counts.items()), columns=["Class", "Hits"])
            fig_pie = px.pie(
                classes_df,
                names="Class",
                values="Hits",
                title="Unique Object Categories Tracked",
                color_discrete_sequence=px.colors.sequential.Electric
            )
            fig_pie.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                font_color="#e2e8f0"
            )
            st.plotly_chart(fig_pie, use_container_width=True, key="class_distribution_chart")
        else:
            st.caption("Awaiting object registrations...")
