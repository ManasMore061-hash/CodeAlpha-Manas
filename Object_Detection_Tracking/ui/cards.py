import streamlit as st
from typing import Dict, Any, Optional

def render_kpi_card(label: str, value: Any, subtext: str = "") -> None:
    """
    Renders a single styled Sci-Fi glowing card.
    """
    sub_html = f"<div style='font-size: 0.7rem; color: #707090;'>{subtext}</div>" if subtext else ""
    st.markdown(f"""
        <div class="sci-card">
            <div class="sci-card-value">{value}</div>
            <div class="sci-card-label">{label}</div>
            {sub_html}
        </div>
    """, unsafe_allow_html=True)

def render_all_kpis(
    active_count: int, 
    session_count: int, 
    fps: float, 
    avg_latency: float,
    system_metrics: Dict[str, Any],
    hands_count: Optional[int] = None
) -> None:
    """
    Renders a row of 4 KPI metrics cards.
    """
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        val = f"{active_count} ({hands_count} Hands)" if hands_count is not None and hands_count > 0 else active_count
        sub = "Objects & Hands in frame" if hands_count is not None and hands_count > 0 else "Tracked in current frame"
        render_kpi_card(
            label="Active Targets",
            value=val,
            subtext=sub
        )
    with col2:
        render_kpi_card(
            label="Unique Session Objects",
            value=session_count,
            subtext="Cumulative unique track IDs"
        )
    with col3:
        render_kpi_card(
            label="Processing Speed",
            value=f"{fps:.1f} FPS",
            subtext=f"Latency: {avg_latency:.1f} ms"
        )
    with col4:
        cpu = system_metrics.get("cpu_percent", 0.0)
        gpu_status = "CUDA Active" if system_metrics.get("gpu_available") else "CPU Only"
        render_kpi_card(
            label="Host Engine load",
            value=f"CPU {cpu:.0f}%",
            subtext=gpu_status
        )
