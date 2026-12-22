
import torch
from functools import lru_cache
from pathlib import Path

from sentence_transformers import SentenceTransformer
from app.core.paths import MODEL_DIR

EMBEDDING_MODEL_NAME = "BAAI/bge-small-en-v1.5"
MODEL_PATH = MODEL_DIR / "bge-small-en-v1.5"


@lru_cache(maxsize=1)
def get_embedding_model() -> SentenceTransformer:
    device = "cuda" if torch.cuda.is_available() else "cpu"

    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Embedding model not found: {MODEL_PATH}"
        )

    print(f"Loading embedding model: {MODEL_PATH}")
    print(f"Embedding device: {device}")

    model = SentenceTransformer(
        str(MODEL_PATH),
        device=device,
        local_files_only=True,
    )

    return model


def generate_embeddings(
    texts: list[str],
) -> list[list[float]]:

    if not texts:
        return []

    model = get_embedding_model()

    embeddings = model.encode(
        texts,
        normalize_embeddings=True,
        show_progress_bar=False,
    )

    return embeddings.tolist()
