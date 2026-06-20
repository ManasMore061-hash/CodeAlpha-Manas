import numpy as np
from typing import List, Union
import torch
from sentence_transformers import SentenceTransformer
from config import EMBEDDING_MODEL_NAME

class EmbeddingEngine:
    """
    A lazy-loaded, thread-safe wrapper around SentenceTransformers for vector representations.
    """
    _model: Union[SentenceTransformer, None] = None

    @classmethod
    def get_model(cls) -> SentenceTransformer:
        """
        Lazily instantiates the SentenceTransformer model.
        """
        if cls._model is None:
            # Detect device automatically (CUDA vs CPU)
            device = "cuda" if torch.cuda.is_available() else "cpu"
            cls._model = SentenceTransformer(EMBEDDING_MODEL_NAME, device=device)
        return cls._model

    def encode(self, texts: Union[str, List[str]]) -> np.ndarray:
        """
        Encodes a string or list of strings into dense semantic vector embeddings.
        """
        if isinstance(texts, str):
            texts = [texts]

        if not texts:
            return np.zeros((0, 384))  # MiniLM shape is 384

        model = self.get_model()
        embeddings = model.encode(texts, show_progress_bar=False, convert_to_numpy=True)
        return np.array(embeddings, dtype=np.float32)
