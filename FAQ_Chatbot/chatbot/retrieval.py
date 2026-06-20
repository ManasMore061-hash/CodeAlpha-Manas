import json
import os
import pandas as pd
import numpy as np
from typing import List, Dict, Any, Tuple, Optional, Union
from sklearn.feature_extraction.text import TfidfVectorizer
from chatbot.preprocessing import TextPreprocessor
from chatbot.embeddings import EmbeddingEngine
from chatbot.similarity import compute_similarity
from config import LEXICAL_WEIGHT, SEMANTIC_WEIGHT

class HybridRetriever:
    """
    Combines TF-IDF lexical matching and SentenceTransformers semantic embeddings
    to perform hybrid search across FAQs.
    """
    def __init__(self, filepath: str) -> None:
        self.filepath = filepath
        self.preprocessor = TextPreprocessor()
        self.embedding_engine = EmbeddingEngine()
        self.vectorizer = TfidfVectorizer()
        
        self.faq_data: List[Dict[str, Any]] = []
        self.corpus_questions: List[str] = []
        self.preprocessed_questions: List[str] = []
        
        self.tfidf_matrix: Optional[np.ndarray] = None
        self.dense_embeddings: Optional[np.ndarray] = None
        
        self.load_and_index()

    @staticmethod
    def validate_dataset(data: Union[List[Dict[str, Any]], pd.DataFrame]) -> Tuple[bool, str]:
        """
        Validates the structure of the dataset. Must contain 'question', 'answer', and 'tag'.
        """
        required_fields = {"question", "answer", "tag"}
        
        if isinstance(data, list):
            if not data:
                return False, "Dataset is empty."
            for idx, entry in enumerate(data):
                if not isinstance(entry, dict):
                    return False, f"Entry at index {idx} is not a valid dictionary."
                missing = required_fields - entry.keys()
                if missing:
                    return False, f"Entry at index {idx} is missing required fields: {list(missing)}"
                # Check for empty strings
                for field in required_fields:
                    if not str(entry[field]).strip():
                        return False, f"Entry at index {idx} contains an empty field: '{field}'."
            return True, "JSON dataset validation successful."
            
        elif isinstance(data, pd.DataFrame):
            if data.empty:
                return False, "CSV dataset is empty."
            missing = required_fields - set(data.columns)
            if missing:
                return False, f"CSV is missing required column headers: {list(missing)}"
            # Check for NaN or empty cells
            for field in required_fields:
                if data[field].isna().any() or (data[field].astype(str).str.strip() == "").any():
                    return False, f"CSV contains empty cells in the required column: '{field}'."
            return True, "CSV dataset validation successful."
            
        return False, "Unsupported dataset type."

    def load_and_index(self, data_override: Optional[List[Dict[str, Any]]] = None) -> None:
        """
        Loads the dataset and fits both Lexical (TF-IDF) and Semantic (Dense) indexes.
        """
        if data_override is not None:
            self.faq_data = data_override
        else:
            if not os.path.exists(self.filepath):
                raise FileNotFoundError(f"FAQ dataset file not found at: {self.filepath}")
                
            # Detect JSON vs CSV
            _, ext = os.path.splitext(self.filepath.lower())
            if ext == ".json":
                with open(self.filepath, "r", encoding="utf-8") as f:
                    data = json.load(f)
                success, msg = self.validate_dataset(data)
                if not success:
                    raise ValueError(f"Dataset structure error: {msg}")
                self.faq_data = data
            elif ext == ".csv":
                df = pd.read_csv(self.filepath)
                success, msg = self.validate_dataset(df)
                if not success:
                    raise ValueError(f"Dataset structure error: {msg}")
                # Convert DataFrame to FAQ list of dicts
                self.faq_data = []
                for idx, row in df.iterrows():
                    self.faq_data.append({
                        "id": idx + 1,
                        "question": str(row["question"]).strip(),
                        "answer": str(row["answer"]).strip(),
                        "tag": str(row["tag"]).strip(),
                        "category": str(row.get("category", "General")).strip()
                    })
            else:
                raise ValueError("Unsupported file extension. Use .json or .csv files.")

        self.corpus_questions = [faq["question"] for faq in self.faq_data]
        self.preprocessed_questions = [
            self.preprocessor.preprocess(q) for q in self.corpus_questions
        ]
        
        # 1. Fit TF-IDF Vectorizer
        self.tfidf_matrix = self.vectorizer.fit_transform(self.preprocessed_questions).toarray()
        
        # 2. Encode Semantic Dense Embeddings
        self.dense_embeddings = self.embedding_engine.encode(self.corpus_questions)

    def retrieve(self, query: str, lexical_weight: float = LEXICAL_WEIGHT, semantic_weight: float = SEMANTIC_WEIGHT) -> List[Dict[str, Any]]:
        """
        Runs hybrid search and returns all FAQs sorted by similarity score.

        Returns:
            List[Dict]: FAQ items with an additional key "hybrid_score".
        """
        cleaned_query = self.preprocessor.preprocess(query)
        
        # 1. TF-IDF Score
        if not cleaned_query or self.tfidf_matrix is None or self.dense_embeddings is None:
            # Handle empty query or empty indexes
            return [{"faq": faq, "score": 0.0} for faq in self.faq_data]

        query_tfidf = self.vectorizer.transform([cleaned_query]).toarray()
        tfidf_similarities = compute_similarity(query_tfidf, self.tfidf_matrix)[0]

        # 2. Semantic Score
        query_dense = self.embedding_engine.encode(query)
        dense_similarities = compute_similarity(query_dense, self.dense_embeddings)[0]

        # 3. Hybrid Combination
        scored_results = []
        for idx, faq in enumerate(self.faq_data):
            lex_score = float(tfidf_similarities[idx])
            sem_score = float(dense_similarities[idx])
            hybrid_score = (lexical_weight * lex_score) + (semantic_weight * sem_score)
            
            # Clamp between 0.0 and 1.0
            hybrid_score = max(0.0, min(1.0, hybrid_score))

            scored_results.append({
                "faq": faq,
                "score": hybrid_score,
                "lexical_score": lex_score,
                "semantic_score": sem_score
            })

        # Sort descending by hybrid score
        scored_results.sort(key=lambda x: x["score"], reverse=True)
        return scored_results
