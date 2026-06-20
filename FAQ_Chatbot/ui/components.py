import streamlit as st
import json
from datetime import datetime
from typing import Dict, Any, List

def render_landing_header() -> None:
    """
    Renders the beautiful glassmorphic title card with an animated glow subtitle.
    """
    st.markdown("""
        <div class="glass-card" style="text-align: center; margin-top: 1rem;">
            <h1 class="gradient-title">🤖 CodeAlpha Support Portal</h1>
            <p class="subtitle-desc">
                SaaS-Grade Enterprise Customer Assistant powered by Hybrid Semantic Embedding search.
            </p>
        </div>
    """, unsafe_allow_html=True)

def render_chat_message(role: str, content: str, timestamp: datetime, response_meta: Dict[str, Any] = None) -> None:
    """
    Renders styled chat bubbles for bot and user with metadata tags and Text-to-Speech nodes.
    """
    time_str = timestamp.strftime("%I:%M %p")
    formatted_content = content.replace("\n", "<br>")
    
    if role == "user":
        st.markdown(
            f'<div style="width: 100%; display: block; overflow: auto; margin-bottom: 0.5rem;">'
            f'<div class="chat-bubble chat-bubble-user">{formatted_content}'
            f'<span class="chat-timestamp">{time_str}</span>'
            f'</div></div>',
            unsafe_allow_html=True
        )
    else:
        # Prepare Speech Synthesis text safely (remove quotes/new lines)
        speech_text = content.replace("'", "\\'").replace("\n", " ")
        tts_button_html = (
            f'<button class="tts-speak-btn" '
            f'style="background: transparent; border: none; cursor: pointer; font-size: 0.95rem; vertical-align: middle; margin-left: 8px;" '
            f'onclick="window.speechSynthesis.cancel(); var u = new SpeechSynthesisUtterance(\'{speech_text}\'); window.speechSynthesis.speak(u);">'
            f'🔊'
            f'</button>'
        )

        meta_html = ""
        bookmark_key = f"bookmark_{timestamp.timestamp()}"
        
        if response_meta and not response_meta.get("low_confidence"):
            score = response_meta["confidence"] * 100
            quality = response_meta["match_quality"]
            tag = response_meta["tag"]
            
            # Select visual status badge
            badge_color = "#00f0ff" if quality == "Excellent Match" else "#00ff7f" if quality == "Good Match" else "#ffb700"
            
            meta_html = (
                f'<div class="chat-meta">'
                f'<span style="color: {badge_color}; font-weight: bold;">✦ {quality} ({score:.0f}%)</span>'
                f' | Source: FAQ Database | Tag: #{tag}'
                f'</div>'
            )

        st.markdown(
            f'<div style="width: 100%; display: block; overflow: auto; margin-bottom: 0.5rem;">'
            f'<div class="chat-bubble chat-bubble-bot">'
            f'<div style="display: flex; justify-content: space-between; align-items: flex-start;">'
            f'<span>{formatted_content}</span>'
            f'{tts_button_html}'
            f'</div>'
            f'{meta_html}'
            f'<span class="chat-timestamp" style="text-align: left;">{time_str}</span>'
            f'</div></div>',
            unsafe_allow_html=True
        )

        # Render bookmark action button dynamically inside streamlit
        if response_meta and not response_meta.get("low_confidence"):
            col1, _ = st.columns([0.15, 0.85])
            with col1:
                # Store FAQ ID in session state bookmark list when clicked
                faq_id = response_meta["id"]
                faq_q = response_meta["best_question"]
                faq_a = content
                
                # Check if already bookmarked
                is_bookmarked = any(f["id"] == faq_id for f in st.session_state.get("bookmarks", []))
                
                btn_label = "⭐ Bookmarked" if is_bookmarked else "⭐ Bookmark"
                if st.button(btn_label, key=bookmark_key):
                    if "bookmarks" not in st.session_state:
                        st.session_state.bookmarks = []
                        
                    if is_bookmarked:
                        # Remove bookmark
                        st.session_state.bookmarks = [f for f in st.session_state.bookmarks if f["id"] != faq_id]
                    else:
                        st.session_state.bookmarks.append({"id": faq_id, "question": faq_q, "answer": faq_a})
                    st.rerun()

def render_confidence_viz(response_meta: Dict[str, Any]) -> None:
    """
    Renders a gauge-like diagnostic interface displaying match weights.
    """
    if not response_meta or response_meta.get("low_confidence"):
        return
        
    score = response_meta["confidence"] * 100
    quality = response_meta["match_quality"]
    
    st.markdown("### 📊 Retrieval Diagnostics")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Overall Confidence", f"{score:.1f}%", help="Weighted rank score (TF-IDF + Embeddings)")
    with col2:
        st.metric("Qualitative Assessment", quality)
    with col3:
        st.metric("Source Database", "FAQ Dataset")

def render_recommendations_and_followups(response_meta: Dict[str, Any], on_suggestion_click) -> None:
    """
    Renders top 3 recommendations and Suggested follow-ups.
    """
    if not response_meta:
        return

    # Recommendations
    if response_meta.get("top_alternatives"):
        with st.expander("📚 Related FAQ Recommendations"):
            for idx, alt in enumerate(response_meta["top_alternatives"]):
                st.markdown(f"**{idx+1}. {alt['question']}** *(Similarity: {alt['score']*100:.0f}%)*")
                st.caption(alt["answer"])

    # Follow-ups (suggested questions)
    if response_meta.get("suggested_follow_ups"):
        st.markdown("#### 💡 Suggested Follow-up Questions")
        # Render clean buttons for suggestions
        cols = st.columns(len(response_meta["suggested_follow_ups"]))
        for i, q in enumerate(response_meta["suggested_follow_ups"]):
            with cols[i]:
                # Unique key
                if st.button(q, key=f"followup_{i}_{hash(q)}"):
                    on_suggestion_click(q)
