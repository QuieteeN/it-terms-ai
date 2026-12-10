"""Lazy singleton embedding model. Never load at FastAPI import/startup."""
from functools import lru_cache
from backend.core.config import get_settings

@lru_cache(maxsize=1)
def get_embedding_model():
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(get_settings().EMBEDDING_MODEL, device='cpu')

def embed(texts: list[str]) -> list[list[float]]:
    model=get_embedding_model()
    return model.encode(texts, normalize_embeddings=True, show_progress_bar=False).tolist()
