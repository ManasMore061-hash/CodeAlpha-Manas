import streamlit as st
import pandas as pd
import plotly.express as px
from typing import Dict, Any
from analytics.metrics import AnalyticsTracker

def render_dashboard(tracker: AnalyticsTracker) -> None:
    """
    Renders the rich analytics dashboard with KPIs and Plotly charts.
    """
    st.markdown("## 📈 Performance & Usage Analytics")
    
    kpis = tracker.get_summary_kpis()
    df = tracker.get_logs_df()
    
    # 1. Top KPI Row
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Conversions", kpis["total_queries"])
    with col2:
        st.metric("Average Confidence", f"{kpis['avg_confidence']:.1f}%")
    with col3:
        st.metric("Avg Latency (ms)", f"{kpis['avg_latency']:.1f} ms")
    with col4:
        st.metric("Most Active Topic", kpis["most_popular_topic"])

    if df.empty:
        st.warning("No conversation logs generated yet in this session. Ask some questions in the Chat tab first to populate the analytics dashboard!")
        return

    # 2. Charts Section
    st.markdown("---")
    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:
        st.subheader("Confidence Score Distribution")
        # Plot confidence histogram
        fig_hist = px.histogram(
            df,
            x="confidence",
            nbins=10,
            title="Search Match Confidences",
            labels={"confidence": "Similarity Score"},
            color_discrete_sequence=["#00f0ff"]
        )
        fig_hist.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font_color="#f1f1f7"
        )
        st.plotly_chart(fig_hist, use_container_width=True)

    with chart_col2:
        st.subheader("Queries by Category")
        # Category Pie chart
        cat_counts = df["category"].value_counts().reset_index()
        cat_counts.columns = ["Category", "Count"]
        fig_pie = px.pie(
            cat_counts,
            names="Category",
            values="Count",
            title="Distribution of Search Categories",
            color_discrete_sequence=px.colors.sequential.Electric
        )
        fig_pie.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            font_color="#f1f1f7"
        )
        st.plotly_chart(fig_pie, use_container_width=True)

    # 3. Third Row
    st.markdown("---")
    st.subheader("Popular Topic Hits")
    # Horizontal bar chart of hit topics
    tag_counts = df[df["tag"] != "Fallback"]["tag"].value_counts().reset_index()
    tag_counts.columns = ["Topic Tag", "Hits"]
    
    if not tag_counts.empty:
        fig_bar = px.bar(
            tag_counts,
            x="Hits",
            y="Topic Tag",
            orientation="h",
            title="Frequently Matched FAQ Tags",
            color="Hits",
            color_continuous_scale="Viridis"
        )
        fig_bar.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font_color="#f1f1f7"
        )
        st.plotly_chart(fig_bar, use_container_width=True)
    else:
        st.caption("No positive matches made yet. All queries fell back.")
