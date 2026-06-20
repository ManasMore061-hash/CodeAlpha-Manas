import streamlit as st
import time
from datetime import datetime
from config import DEFAULT_FAQ_PATH
from chatbot.retrieval import HybridRetriever
from chatbot.response_engine import ResponseEngine
from analytics.metrics import AnalyticsTracker
from ui.styles import inject_theme_styles
from ui.components import (
    render_landing_header,
    render_chat_message,
    render_confidence_viz,
    render_recommendations_and_followups
)
from ui.sidebar import render_sidebar
from ui.dashboard import render_dashboard

# Ensure session state variables exist
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "bookmarks" not in st.session_state:
    st.session_state.bookmarks = []
if "temp_query" not in st.session_state:
    st.session_state.temp_query = None
if "current_faq_path" not in st.session_state:
    st.session_state.current_faq_path = DEFAULT_FAQ_PATH

# 1. Initialize Core Engines (cached for performance)
@st.cache_resource
def get_retriever(filepath: str) -> HybridRetriever:
    return HybridRetriever(filepath)

# Load retriever
try:
    retriever = get_retriever(st.session_state.current_faq_path)
except Exception as e:
    st.error(f"Failed to initialize search engine: {e}")
    st.stop()

# Load tracker & response engine
tracker = AnalyticsTracker()

# Callbacks for Sidebar Actions
def handle_dataset_reload(new_path: str) -> None:
    st.session_state.current_faq_path = new_path
    st.cache_resource.clear()

def handle_clear_chat() -> None:
    st.session_state.chat_history = []

def handle_suggestion_click(q: str) -> None:
    st.session_state.temp_query = q

# 2. Render Sidebar Panel
sidebar_opts = render_sidebar(
    retriever=retriever,
    on_dataset_reload=handle_dataset_reload,
    on_clear_chat=handle_clear_chat
)

# 3. Inject CSS styling matching selected theme
inject_theme_styles(sidebar_opts["theme"])

# 4. App Tab Navigation Layout
tab_chat, tab_dashboard = st.tabs(["💬 FAQ Chatbot", "📈 Analytics Dashboard"])

with tab_chat:
    # Render Beautiful Glassmorphism Landing Header
    render_landing_header()
    
    # Render Chat Bubble Feed
    for msg in st.session_state.chat_history:
        render_chat_message(
            role=msg["role"],
            content=msg["content"],
            timestamp=msg["time"],
            response_meta=msg.get("meta")
        )

    # 5. Process Ingestion & Query Matching
    query_to_process = None
    
    # Case A: User clicked a suggestion
    if st.session_state.temp_query:
        query_to_process = st.session_state.temp_query
        st.session_state.temp_query = None  # Clear temporary state
    
    # Case B: User typed a question
    else:
        user_query = st.chat_input("Ask a question...")
        if user_query:
            query_to_process = user_query

    # Process query
    if query_to_process:
        # Save and render User query bubble
        user_time = datetime.now()
        render_chat_message(role="user", content=query_to_process, timestamp=user_time)
        st.session_state.chat_history.append({
            "role": "user",
            "content": query_to_process,
            "time": user_time
        })
        
        # Ingest and measure similarity retrieval time
        start_time = time.time()
        scored_results = retriever.retrieve(
            query=query_to_process,
            lexical_weight=sidebar_opts["lexical_weight"],
            semantic_weight=sidebar_opts["semantic_weight"]
        )
        
        response_engine = ResponseEngine(confidence_threshold=sidebar_opts["threshold"])
        response = response_engine.format_response(query_to_process, scored_results)
        
        latency = time.time() - start_time
        
        # Save search analytics
        tracker.log_query(query_to_process, response, latency)
        
        # Save and render Bot query bubble
        bot_time = datetime.now()
        render_chat_message(
            role="assistant",
            content=response["answer"],
            timestamp=bot_time,
            response_meta=response
        )
        
        st.session_state.chat_history.append({
            "role": "assistant",
            "content": response["answer"],
            "time": bot_time,
            "meta": response
        })
        
        # Display immediate metrics diagnostic card
        render_confidence_viz(response)
        
        # Display recommendations & followups
        render_recommendations_and_followups(response, handle_suggestion_click)
        st.rerun()

with tab_dashboard:
    # Render Analytics dashboard panel
    render_dashboard(tracker)
