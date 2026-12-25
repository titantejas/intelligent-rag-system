
from functools import lru_cache

from app.core.paths import MODEL_DIR

EMBEDDING_MODEL_NAME = "BAAI/bge-small-en-v1.5"
MODEL_PATH = MODEL_DIR / "bge-small-en-v1.5"


@lru_cache(maxsize=1)
def get_embedding_model():

    # Load heavy ML libraries only when embeddings are needed.
    import torch
    from sentence_transformers import SentenceTransformer

    device = "cuda" if torch.cuda.is_available() else "cpu"

    if MODEL_PATH.exists():
        print(f"Loading local embedding model: {MODEL_PATH}")

        model = SentenceTransformer(
            str(MODEL_PATH),
            device=device,
            local_files_only=True,
        )
    else:
        print(f"Downloading embedding model: {EMBEDDING_MODEL_NAME}")

        model = SentenceTransformer(
            EMBEDDING_MODEL_NAME,
            device=device,
        )

    print(f"Embedding device: {device}")
    return model


def generate_embeddings(texts: list[str]) -> list[list[float]]:

    if not texts:
        return []

    model = get_embedding_model()

    embeddings = model.encode(
        texts,
        normalize_embeddings=True,
        show_progress_bar=False,
    )

    return embeddings.tolist()
