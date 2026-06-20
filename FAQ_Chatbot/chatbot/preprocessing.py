import os
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import WordNetLemmatizer
import string
from typing import List
from config import NLTK_DATA_DIR

# Ensure download directory is set in NLTK paths
if NLTK_DATA_DIR not in nltk.data.path:
    nltk.data.path.append(NLTK_DATA_DIR)

def ensure_nltk_resources() -> None:
    """
    Checks and downloads NLTK packages to local project directory safely.
    """
    resources = {
        "tokenizers/punkt": "punkt",
        "tokenizers/punkt_tab": "punkt_tab",
        "corpora/stopwords": "stopwords",
        "corpora/wordnet": "wordnet"
    }
    for resource_path, download_name in resources.items():
        try:
            nltk.data.find(resource_path)
        except LookupError:
            nltk.download(download_name, download_dir=NLTK_DATA_DIR, quiet=True)

# Run download check automatically
ensure_nltk_resources()

class TextPreprocessor:
    """
    Provides standard NLP text preprocessing pipeline.
    """
    def __init__(self) -> None:
        self.lemmatizer = WordNetLemmatizer()
        self.stop_words = set(stopwords.words("english"))
        self.punctuation = set(string.punctuation)

    def preprocess(self, text: str) -> str:
        """
        Tokenizes, lowercases, removes punctuation/stopwords, and lemmatizes raw string.
        """
        if not text or not isinstance(text, str):
            return ""

        text_lower = text.lower()
        tokens: List[str] = word_tokenize(text_lower)

        cleaned_tokens: List[str] = []
        for token in tokens:
            token = token.strip()
            if token and token not in self.stop_words and token not in self.punctuation:
                # Apply lemmatization
                lemmatized = self.lemmatizer.lemmatize(token)
                cleaned_tokens.append(lemmatized)

        return " ".join(cleaned_tokens)
