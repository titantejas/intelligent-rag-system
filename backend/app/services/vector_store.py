
from typing import List, Dict, Any

import chromadb

from app.core.paths import CHROMA_DIR
from app.services.embeddings import generate_embeddings


# Initialize persistent ChromaDB using the central application path.
client = chromadb.PersistentClient(
    path=str(CHROMA_DIR)
)

collection = client.get_or_create_collection(
    name="pdf_chunks",
    metadata={
        "hnsw:space": "cosine"
    },
)


def add_chunks(chunks: List[Dict[str, Any]]) -> int:
    if not chunks:
        return 0

    # Never store an unowned vector.
    for chunk in chunks:
        if chunk.get("user_id") is None:
            raise ValueError(
                "Every document chunk must have a valid user_id."
            )

    texts = [chunk["text"] for chunk in chunks]
    ids = [chunk["chunk_id"] for chunk in chunks]

    metadatas = [
        {
            "user_id": chunk["user_id"],
            "document_id": chunk["document_id"],
            "filename": chunk["filename"],
            "page_number": chunk["page_number"],
            "chunk_index": chunk["chunk_index"],
        }
        for chunk in chunks
    ]

    print(f"Generating embeddings for {len(texts)} chunks...")

    embeddings = generate_embeddings(texts)

    print(f"Storing {len(embeddings)} vectors in ChromaDB...")

    collection.add(
        ids=ids,
        embeddings=embeddings,
        documents=texts,
        metadatas=metadatas,
    )

    return len(embeddings)


def search_similar_chunks(
    query: str,
    top_k: int = 5,
    document_id: str | None = None,
    user_id: int | None = None,
) -> Dict[str, Any]:

    query_embedding = generate_embeddings([query])[0]

    query_kwargs = {
        "query_embeddings": [query_embedding],
        "n_results": top_k,
    }

    # Preserve user ownership and document filters.
    conditions = []

    if user_id is not None:
        conditions.append({"user_id": user_id})

    if document_id is not None:
        conditions.append({"document_id": document_id})

    if len(conditions) == 1:
        query_kwargs["where"] = conditions[0]

    elif len(conditions) > 1:
        query_kwargs["where"] = {
            "$and": conditions
        }

    return collection.query(**query_kwargs)


def get_collection_count() -> int:
    return collection.count()


def delete_document_chunks(
    document_id: str,
) -> int:
    """
    Delete all ChromaDB chunks belonging to a document.
    """

    results = collection.get(
        where={
            "document_id": document_id
        }
    )

    ids = results.get("ids", [])

    if not ids:
        return 0

    collection.delete(ids=ids)

    return len(ids)
