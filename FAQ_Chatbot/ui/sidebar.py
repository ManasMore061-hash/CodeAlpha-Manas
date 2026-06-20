import streamlit as st
import json
import pandas as pd
from typing import Callable, Any, Optional
from chatbot.retrieval import HybridRetriever

def render_sidebar(
    retriever: HybridRetriever,
    on_dataset_reload: Callable[[str], None],
    on_clear_chat: Callable[[], None]
) -> Any:
    """
    Renders the dashboard control sidebar. Returns a dictionary of user options.
    """
    options = {}
    
    st.sidebar.markdown("""
        <div style="text-align: center; padding: 0.5rem 0 1rem 0;">
            <h2 style="color: #00f0ff; margin-bottom: 0;">🛠️ Control Panel</h2>
            <small style="color: #a09dbd;">SaaS Config Portal</small>
        </div>
    """, unsafe_allow_html=True)

    # 1. Theme Configuration
    st.sidebar.subheader("🎨 Customization")
    options["theme"] = st.sidebar.selectbox(
        "Theme Mode",
        options=["dark", "light"],
        index=0,
        help="Switch between Dark Glassmorphism and Light stylesheet."
    )

    # 2. Similarity Threshold
    options["threshold"] = st.sidebar.slider(
        "Confidence Threshold",
        min_value=0.1,
        max_value=1.0,
        value=0.55,
        step=0.05,
        help="Minimum similarity required to retrieve answers."
    )

    # 3. Retrieval Weights
    st.sidebar.subheader("⚙️ Search Weighting")
    options["lexical_weight"] = st.sidebar.slider(
        "Lexical Weight (TF-IDF)",
        min_value=0.0,
        max_value=1.0,
        value=0.30,
        step=0.10,
        help="Weight assigned to keyword matches."
    )
    options["semantic_weight"] = 1.0 - options["lexical_weight"]
    st.sidebar.caption(f"Semantic Weight (MiniLM): **{options['semantic_weight']:.2f}**")

    # 4. Database Statistics
    st.sidebar.subheader("📊 Database Stats")
    total_faqs = len(retriever.faq_data)
    categories = set(faq.get("category", "General") for faq in retriever.faq_data)
    
    st.sidebar.info(
        f"**Loaded FAQs:** {total_faqs} items\n\n"
        f"**Topic Categories:** {len(categories)}\n\n"
        f"**Active Embeddings:** 384-dim Dense Vectors"
    )

    # 5. Bookmarked FAQ Panel
    st.sidebar.subheader("⭐ Saved Favorites")
    bookmarks = st.session_state.get("bookmarks", [])
    if not bookmarks:
        st.sidebar.caption("No bookmarked questions yet.")
    else:
        for b in bookmarks:
            with st.sidebar.container():
                st.markdown(f"""
                    <div class="fav-card">
                        <strong>Q: {b['question']}</strong><br/>
                        <span style="font-size: 0.8rem; opacity: 0.85;">A: {b['answer'][:60]}...</span>
                    </div>
                """, unsafe_allow_html=True)
        if st.sidebar.button("Clear Bookmarks"):
            st.session_state.bookmarks = []
            st.rerun()

    # 6. Admin Panel: File Upload & Reload
    st.sidebar.subheader("📤 Admin: Upload Knowledge Base")
    uploaded_file = st.sidebar.file_uploader(
        "Upload JSON or CSV",
        type=["json", "csv"],
        help="Requires 'question', 'answer', and 'tag' columns/fields."
    )

    if uploaded_file is not None:
        if st.sidebar.button("Process & Load Dataset"):
            try:
                # Read and validate
                name, ext = os.path.splitext(uploaded_file.name.lower())
                
                if ext == ".json":
                    raw_data = json.load(uploaded_file)
                    success, msg = HybridRetriever.validate_dataset(raw_data)
                    if not success:
                        st.sidebar.error(f"Validation Error: {msg}")
                    else:
                        # Save it
                        save_path = os.path.join(os.path.dirname(retriever.filepath), "faq.json")
                        with open(save_path, "w", encoding="utf-8") as f:
                            json.dump(raw_data, f, indent=2)
                        on_dataset_reload(save_path)
                        st.sidebar.success("Successfully loaded JSON dataset!")
                        st.rerun()
                        
                elif ext == ".csv":
                    df = pd.read_csv(uploaded_file)
                    success, msg = HybridRetriever.validate_dataset(df)
                    if not success:
                        st.sidebar.error(f"Validation Error: {msg}")
                    else:
                        save_path = os.path.join(os.path.dirname(retriever.filepath), "faq.csv")
                        df.to_csv(save_path, index=False)
                        on_dataset_reload(save_path)
                        st.sidebar.success("Successfully loaded CSV dataset!")
                        st.rerun()
            except Exception as e:
                st.sidebar.error(f"Upload error: {e}")

    # 7. Action Buttons
    st.sidebar.subheader("💾 Session Actions")
    col1, col2 = st.sidebar.columns(2)
    with col1:
        if st.button("🗑️ Clear Chat", on_click=on_clear_chat):
            pass
    with col2:
        # Export logic
        logs = st.session_state.get("chat_history", [])
        if logs:
            md_content = "# Chat History Export\n\n"
            for msg in logs:
                role = "User" if msg["role"] == "user" else "Assistant"
                md_content += f"**{role}** ({msg['time']}): {msg['content']}\n\n"
            st.download_button(
                label="📥 Export Chat",
                data=md_content,
                file_name="chat_export.md",
                mime="text/markdown"
            )

    return options
