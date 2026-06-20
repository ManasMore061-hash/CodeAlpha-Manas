import streamlit as st
import pandas as pd
from typing import Dict, Any, List
from core.performance import PerformanceMonitor
from ui.cards import render_all_kpis
from ui.charts import render_analytics_charts

def render_top_header(current_model: str, is_running: bool) -> None:
    """
    Renders the futuristic top logo and dashboard header bar.
    """
    status_text = "LIVE FEED ACTIVE" if is_running else "STREAM IDLE"
    status_class = "status-pill"
    
    st.markdown(
        f'<div class="dashboard-header">'
        f'<div>'
        f'<h1 class="glow-title" style="margin: 0; display: inline-block;">🛰️ CodeAlpha AI Command Center</h1>'
        f'<div style="font-size: 0.8rem; color: #a0a0c0; margin-top: 0.25rem;">'
        f'Enterprise Real-time Object Detection & Spatial Tracking'
        f'</div>'
        f'</div>'
        f'<div style="text-align: right;">'
        f'<span class="{status_class}">{status_text}</span>'
        f'<div style="font-size: 0.75rem; color: #a0a0c0; margin-top: 0.35rem; font-family: monospace;">'
        f'Model: {current_model} | Latency: Realtime'
        f'</div>'
        f'</div>'
        f'</div>',
        unsafe_allow_html=True
    )

def render_event_log(events: List[Dict[str, Any]]) -> None:
    """
    Renders the live scrolling event log in an HTML container.
    """
    st.markdown("### 📋 Security Live Incident Log")
    
    if not events:
        st.markdown(
            '<div style="height: 250px; background: rgba(0,0,0,0.2); border-radius: 8px; border: 1px dashed rgba(255,255,255,0.1); display: flex; align-items: center; justify-content: center; color: #707090;">'
            'Awaiting incident events...'
            '</div>',
            unsafe_allow_html=True
        )
        return

    # Compile HTML log entries
    log_rows = []
    for ev in events[:10]:  # Show top 10 newest
        type_style = "color: #ff0055; font-weight: bold;" if ev["type"] == "Intrusion" else "color: #00f0ff;"
        log_rows.append(
            f'<div style="padding: 0.45rem 0; border-bottom: 1px solid rgba(255,255,255,0.05); font-size: 0.85rem;">'
            f'<span class="log-timestamp">[{ev["timestamp"]}]</span> '
            f'<span style="{type_style}">[{ev["type"]}]</span> '
            f'<span style="color: #e2e8f0;">{ev["message"]}</span>'
            f'</div>'
        )
        
    log_content = "".join(log_rows)
    st.markdown(
        f'<div style="height: 250px; overflow-y: auto; background: rgba(10, 8, 20, 0.6); padding: 0.75rem; border-radius: 8px; border: 1px solid rgba(0, 240, 255, 0.15); font-family: \'Courier New\', Courier, monospace;">'
        f'{log_content}'
        f'</div>',
        unsafe_allow_html=True
    )

def render_hw_hud(monitor: PerformanceMonitor) -> None:
    """
    Renders the bottom hardware utilization panel.
    """
    st.markdown("### 🎛️ Host Hardware Utilization")
    stats = monitor.get_system_usage()
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.progress(stats["cpu_percent"] / 100.0)
        st.caption(f"💻 CPU Load: **{stats['cpu_percent']:.1f}%**")
    with col2:
        st.progress(stats["ram_percent"] / 100.0)
        st.caption(f"💾 RAM Allocation: **{stats['ram_percent']:.1f}%**")
    with col3:
        if stats["gpu_available"]:
            st.progress(stats["gpu_vram_percent"] / 100.0)
            st.caption(f"⚡ GPU VRAM: **{stats['gpu_vram_percent']:.1f}%** ({stats['gpu_name']})")
        else:
            st.progress(0.0)
            st.caption("⚡ GPU VRAM: **N/A** (CPU Mode Active)")
