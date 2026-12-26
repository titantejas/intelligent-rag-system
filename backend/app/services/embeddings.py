
import os
from functools import lru_cache

from app.core.paths import MODEL_DIR

EMBEDDING_MODEL_NAME = "BAAI/bge-small-en-v1.5"
MODEL_PATH = MODEL_DIR / "bge-small-en-v1.5"
FASTEMBED_CACHE_DIR = MODEL_DIR / "fastembed"

EMBEDDING_PROVIDER = os.getenv(
    "EMBEDDING_PROVIDER",
    "sentence_transformers",
).strip().lower()

EMBEDDING_BATCH_SIZE = int(
    os.getenv("EMBEDDING_BATCH_SIZE", "8")
)


@lru_cache(maxsize=1)
def get_embedding_model():
    if EMBEDDING_PROVIDER == "fastembed":
        from fastembed import TextEmbedding

        FASTEMBED_CACHE_DIR.mkdir(
            parents=True,
            exist_ok=True,
        )

        print("Loading BGE model using FastEmbed/ONNX...")

        model = TextEmbedding(
            model_name=EMBEDDING_MODEL_NAME,
            cache_dir=str(FASTEMBED_CACHE_DIR),
            threads=1,
        )

        print("FastEmbed model loaded.")
        return model

    if EMBEDDING_PROVIDER == "sentence_transformers":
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

    raise ValueError(
        f"Unsupported EMBEDDING_PROVIDER: {EMBEDDING_PROVIDER}"
    )


def generate_embeddings(
    texts: list[str],
) -> list[list[float]]:

    if not texts:
        return []

    model = get_embedding_model()
    results = []

    for start in range(0, len(texts), EMBEDDING_BATCH_SIZE):
        batch = texts[
            start:start + EMBEDDING_BATCH_SIZE
        ]

        if EMBEDDING_PROVIDER == "fastembed":
            embeddings = model.embed(
                batch,
                batch_size=EMBEDDING_BATCH_SIZE,
            )

            results.extend(
                embedding.tolist()
                for embedding in embeddings
            )

        else:
            embeddings = model.encode(
                batch,
                batch_size=EMBEDDING_BATCH_SIZE,
                normalize_embeddings=True,
                show_progress_bar=False,
            )

            results.extend(embeddings.tolist())

    return results
