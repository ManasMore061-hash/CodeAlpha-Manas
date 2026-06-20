import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

def compute_similarity(vector_a: np.ndarray, vector_b: np.ndarray) -> np.ndarray:
    """
    Computes the cosine similarity matrix between two sets of vectors.

    Args:
        vector_a (np.ndarray): Query vector or matrix.
        vector_b (np.ndarray): Corpus vector matrix.

    Returns:
        np.ndarray: Cosine similarity scores matrix.
    """
    # Reshape vectors if 1D
    if vector_a.ndim == 1:
        vector_a = vector_a.reshape(1, -1)
    if vector_b.ndim == 1:
        vector_b = vector_b.reshape(1, -1)

    # Clean zero-vectors to avoid division-by-zero causing NaNs
    norm_a = np.linalg.norm(vector_a, axis=1, keepdims=True)
    norm_b = np.linalg.norm(vector_b, axis=1, keepdims=True)
    
    # Replace zeros with epsilon
    norm_a[norm_a == 0] = 1e-9
    norm_b[norm_b == 0] = 1e-9
    
    vector_a_normalized = vector_a / norm_a
    vector_b_normalized = vector_b / norm_b

    return cosine_similarity(vector_a_normalized, vector_b_normalized)
