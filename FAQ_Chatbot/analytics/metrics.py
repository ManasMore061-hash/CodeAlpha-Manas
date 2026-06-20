import streamlit as st
import pandas as pd
import datetime
import time
from typing import List, Dict, Any

class AnalyticsTracker:
    """
    Manages session-state conversation metrics, KPI calculations, and logs.
    """
    def __init__(self) -> None:
        # Initialize log storage in Streamlit session state
        if "analytics_logs" not in st.session_state:
            st.session_state.analytics_logs = []
        if "faq_hits" not in st.session_state:
            st.session_state.faq_hits = {}  # FAQ ID/tag -> hit count

    def log_query(self, query: str, response: Dict[str, Any], latency: float) -> None:
        """
        Logs a conversation interaction.
        """
        log_entry = {
            "timestamp": datetime.datetime.now(),
            "query": query,
            "answer": response["answer"],
            "confidence": response["confidence"],
            "match_quality": response["match_quality"],
            "category": response["category"] if response["category"] else "Fallback",
            "tag": response["tag"] if response["tag"] else "Fallback",
            "latency_ms": latency * 1000.0,
            "faq_id": response["id"]
        }
        st.session_state.analytics_logs.append(log_entry)
        
        # Track hit count
        if response["id"] is not None:
            tag = response["tag"]
            st.session_state.faq_hits[tag] = st.session_state.faq_hits.get(tag, 0) + 1

    def get_logs_df(self) -> pd.DataFrame:
        """
        Converts session logs to a Pandas DataFrame.
        """
        logs = st.session_state.analytics_logs
        if not logs:
            return pd.DataFrame(columns=[
                "timestamp", "query", "answer", "confidence", 
                "match_quality", "category", "tag", "latency_ms", "faq_id"
            ])
        return pd.DataFrame(logs)

    def get_summary_kpis(self) -> Dict[str, Any]:
        """
        Calculates KPIs from current session logs.
        """
        df = self.get_logs_df()
        if df.empty:
            return {
                "total_queries": 0,
                "avg_confidence": 0.0,
                "avg_latency": 0.0,
                "success_rate": 0.0,
                "most_popular_topic": "None"
            }

        total_queries = len(df)
        avg_confidence = df["confidence"].mean() * 100
        avg_latency = df["latency_ms"].mean()
        
        # Success rate = matches above fallback threshold (non-Fallback tag)
        successful_matches = len(df[df["tag"] != "Fallback"])
        success_rate = (successful_matches / total_queries) * 100

        # Most searched topic
        valid_tags = df[df["tag"] != "Fallback"]
        most_popular = "None"
        if not valid_tags.empty:
            most_popular = str(valid_tags["tag"].mode()[0])

        return {
            "total_queries": total_queries,
            "avg_confidence": avg_confidence,
            "avg_latency": avg_latency,
            "success_rate": success_rate,
            "most_popular_topic": most_popular
        }
