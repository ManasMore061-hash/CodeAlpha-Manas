import streamlit as st

def inject_dashboard_styles() -> None:
    """
    Injects custom Dark Sci-Fi CSS rules into the Streamlit dashboard app.
    """
    css = """
    <style>
        /* Base page adjustments */
        .stApp {
            background: linear-gradient(135deg, #070614, #0d0a21, #06050e) !important;
            color: #e2e8f0 !important;
            font-family: 'Inter', -apple-system, sans-serif;
        }
        
        /* Glassmorphic dashboard container panels */
        .dashboard-panel {
            background: rgba(18, 14, 38, 0.45);
            border: 1px solid rgba(0, 240, 255, 0.15);
            border-radius: 16px;
            padding: 1.25rem;
            backdrop-filter: blur(16px);
            -webkit-backdrop-filter: blur(16px);
            margin-bottom: 1.25rem;
            box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.3);
            transition: all 0.3s ease;
        }
        
        .dashboard-panel:hover {
            border-color: rgba(0, 240, 255, 0.35);
            box-shadow: 0 8px 32px 0 rgba(0, 240, 255, 0.1);
        }

        /* Glowing titles */
        .glow-title {
            background: linear-gradient(90deg, #00f0ff, #7000ff);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            font-weight: 800;
            font-size: 2.2rem;
            letter-spacing: -0.5px;
            text-shadow: 0 0 40px rgba(0, 240, 255, 0.2);
            text-align: center;
        }

        /* Dashboard header bar */
        .dashboard-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            background: rgba(18, 14, 38, 0.65);
            border: 1px solid rgba(0, 240, 255, 0.2);
            padding: 1rem 2rem;
            border-radius: 12px;
            margin-bottom: 1.5rem;
            backdrop-filter: blur(10px);
        }

        .status-pill {
            background: rgba(0, 255, 127, 0.15);
            border: 1px solid #00ff7f;
            color: #00ff7f;
            padding: 0.25rem 0.75rem;
            border-radius: 20px;
            font-size: 0.8rem;
            font-weight: bold;
            display: inline-block;
        }

        /* Sci-Fi glowing metric cards */
        .sci-card {
            background: rgba(0, 240, 255, 0.04);
            border: 1px solid rgba(0, 240, 255, 0.15);
            border-left: 4px solid #00f0ff;
            border-radius: 12px;
            padding: 1rem;
            text-align: center;
            transition: all 0.2s ease-in-out;
        }

        .sci-card:hover {
            transform: scale(1.02);
            border-color: #00f0ff;
            box-shadow: 0 0 15px rgba(0, 240, 255, 0.25);
        }

        .sci-card-value {
            font-size: 1.85rem;
            font-weight: 800;
            color: #00f0ff;
            margin-bottom: 0.25rem;
            text-shadow: 0 0 8px rgba(0, 240, 255, 0.4);
        }

        .sci-card-label {
            font-size: 0.75rem;
            color: #a0a0c0;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }

        /* Style event log timestamps */
        .log-timestamp {
            color: #00f0ff;
            font-family: monospace;
            font-weight: bold;
            margin-right: 0.5rem;
        }
        
        .log-alert {
            color: #ff0055;
            font-weight: bold;
        }

        /* Sidebar overrides */
        [data-testid="stSidebar"] {
            background-color: rgba(10, 8, 20, 0.98) !important;
            border-right: 1px solid rgba(0, 240, 255, 0.15);
        }
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)
