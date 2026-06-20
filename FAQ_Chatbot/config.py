import os
from typing import Dict, Any

# Base Directories
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
NLTK_DATA_DIR = os.path.join(BASE_DIR, "nltk_data")
MODELS_DIR = os.path.join(BASE_DIR, "models")
ASSETS_DIR = os.path.join(BASE_DIR, "assets")

# Ensure critical directories exist
for folder in [DATA_DIR, NLTK_DATA_DIR, MODELS_DIR, ASSETS_DIR]:
    os.makedirs(folder, exist_ok=True)

# File Paths
DEFAULT_FAQ_PATH = os.path.join(DATA_DIR, "faq.json")

# Model configurations
EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2"

# Retrieval weighting
# Default hybrid weight: 30% lexical (TF-IDF), 70% semantic (embeddings)
LEXICAL_WEIGHT = 0.30
SEMANTIC_WEIGHT = 0.70

# Default thresholds
DEFAULT_CONFIDENCE_THRESHOLD = 0.55

# Color Palettes for UI Theme Customization
THEME_PALETTES: Dict[str, Dict[str, str]] = {
    "dark": {
        "bg_gradient": "linear-gradient(135deg, #0f0c1b, #15102a, #0c0818)",
        "card_bg": "rgba(25, 20, 45, 0.45)",
        "text_primary": "#f1f1f7",
        "text_secondary": "#a09dbd",
        "accent": "#00f0ff",
        "accent_gradient": "linear-gradient(90deg, #00f0ff, #7000ff)",
        "user_bubble": "rgba(112, 0, 255, 0.25)",
        "bot_bubble": "rgba(25, 20, 45, 0.65)",
        "border": "rgba(0, 240, 255, 0.15)",
        "input_bg": "rgba(10, 8, 20, 0.6)"
    },
    "light": {
        "bg_gradient": "linear-gradient(135deg, #f4f5fa, #eaeef8, #f0f3fd)",
        "card_bg": "rgba(255, 255, 255, 0.65)",
        "text_primary": "#1e2238",
        "text_secondary": "#636888",
        "accent": "#4f46e5",
        "accent_gradient": "linear-gradient(90deg, #4f46e5, #06b6d4)",
        "user_bubble": "rgba(79, 70, 229, 0.15)",
        "bot_bubble": "rgba(255, 255, 255, 0.8)",
        "border": "rgba(79, 70, 229, 0.2)",
        "input_bg": "rgba(255, 255, 255, 0.8)"
    }
}

# Ollama model configuration
OLLAMA_MODEL = "mistral:latest"
