from functools import lru_cache
import numpy as np
from sentence_transformers import SentenceTransformer
from app.core.config import get_settings

@lru_cache
def get_model():
    return SentenceTransformer(get_settings().embedding_model)

def embed_texts(texts: list[str]) -> np.ndarray:
    model = get_model()
    vectors = model.encode(texts, normalize_embeddings=True, convert_to_numpy=True, show_progress_bar=False)
    return np.asarray(vectors, dtype="float32")
