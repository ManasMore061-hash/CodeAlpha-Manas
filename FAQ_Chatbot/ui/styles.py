import streamlit as st
from config import THEME_PALETTES

def inject_theme_styles(theme: str = "dark") -> None:
    """
    Injects custom CSS styling based on the active theme ('dark' or 'light').
    """
    palette = THEME_PALETTES.get(theme, THEME_PALETTES["dark"])
    
    # Custom CSS defining Glassmorphic UI design system
    css = f"""
    <style>
        /* Base page styling */
        .stApp {{
            background: {palette['bg_gradient']} !important;
            color: {palette['text_primary']} !important;
            font-family: 'Inter', 'Outfit', -apple-system, sans-serif;
        }}
        
        /* Glassmorphism panel cards */
        .glass-card {{
            background: {palette['card_bg']};
            border: 1px solid {palette['border']};
            border-radius: 16px;
            padding: 1.5rem;
            backdrop-filter: blur(16px);
            -webkit-backdrop-filter: blur(16px);
            margin-bottom: 1.25rem;
            box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.2);
            transition: all 0.3s ease-in-out;
        }}
        
        .glass-card:hover {{
            box-shadow: 0 12px 40px 0 rgba(0, 240, 255, 0.1);
            transform: translateY(-2px);
        }}
        
        /* Modern chat containers */
        .chat-bubble {{
            padding: 1rem 1.25rem;
            border-radius: 16px;
            margin-bottom: 0.8rem;
            max-width: 75%;
            font-size: 0.95rem;
            line-height: 1.5;
            display: inline-block;
            box-shadow: 0 4px 15px rgba(0,0,0,0.08);
            position: relative;
        }}
        
        .chat-bubble-user {{
            background: {palette['user_bubble']} !important;
            color: {palette['text_primary']} !important;
            border: 1px solid {palette['border']};
            border-bottom-right-radius: 4px;
            float: right;
            clear: both;
        }}
        
        .chat-bubble-bot {{
            background: {palette['bot_bubble']} !important;
            color: {palette['text_primary']} !important;
            border: 1px solid rgba(255, 255, 255, 0.08);
            border-bottom-left-radius: 4px;
            float: left;
            clear: both;
        }}
        
        .chat-timestamp {{
            font-size: 0.72rem;
            color: {palette['text_secondary']};
            margin-top: 0.35rem;
            display: block;
            text-align: right;
        }}

        .chat-meta {{
            font-size: 0.7rem;
            color: {palette['accent']};
            margin-top: 0.25rem;
            font-family: monospace;
        }}
        
        /* Gradient titles */
        .gradient-title {{
            background: {palette['accent_gradient']};
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            font-weight: 800;
            font-size: 2.5rem;
            letter-spacing: -0.5px;
            margin-bottom: 0.5rem;
            text-align: center;
        }}
        
        .subtitle-desc {{
            color: {palette['text_secondary']};
            font-size: 1.1rem;
            text-align: center;
            margin-bottom: 2rem;
        }}
        
        /* Sidebar styling overrides */
        [data-testid="stSidebar"] {{
            background-color: rgba(15, 12, 27, 0.95) !important;
            border-right: 1px solid {palette['border']};
        }}
        
        /* Custom buttons styling */
        .stButton>button {{
            background: {palette['card_bg']} !important;
            color: {palette['text_primary']} !important;
            border: 1px solid {palette['border']} !important;
            border-radius: 10px !important;
            font-weight: 600 !important;
            transition: all 0.2s ease;
        }}
        
        .stButton>button:hover {{
            background: {palette['accent_gradient']} !important;
            color: #ffffff !important;
            border-color: transparent !important;
            box-shadow: 0 0 10px {palette['accent']};
        }}

        /* Bookmarked/Favorite FAQ pill card */
        .fav-card {{
            background: rgba(255, 255, 255, 0.03);
            border-left: 3px solid {palette['accent']};
            padding: 0.5rem;
            margin-bottom: 0.5rem;
            border-radius: 4px;
            font-size: 0.85rem;
        }}
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)
