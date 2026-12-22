
from typing import Any, Dict, List

from app.services.vector_store import search_similar_chunks


DEFAULT_DISTANCE_THRESHOLD = 0.50
DEFAULT_TOP_K = 5


def retrieve_relevant_chunks(
    query: str,
    top_k: int = DEFAULT_TOP_K,
    document_id: str | None = None,
    user_id: int | None = None,
    distance_threshold: float = DEFAULT_DISTANCE_THRESHOLD,
) -> List[Dict[str, Any]]:
    """
    Retrieve relevant chunks from ChromaDB.

    Normal user:
        Searches only their own documents.

    Admin:
        Pass user_id=None to search across all users.

    Retrieval pipeline:
        Query
          ↓
        ChromaDB
          ↓
        User/document filtering
          ↓
        Candidate expansion
          ↓
        Similarity filtering
          ↓
        Duplicate filtering
          ↓
        Top-K results
    """

    # 1. Validate query
    if not query or not query.strip():
        return []

    query = query.strip()

    # 2. Validate top_k
    top_k = max(1, min(top_k, 10))

    # 3. Retrieve expanded candidate set
    candidate_count = max(top_k * 3, 10)

    results = search_similar_chunks(
        query=query,
        top_k=candidate_count,
        document_id=document_id,
        user_id=user_id,
    )

    documents = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]
    ids = results.get("ids", [[]])[0]

    retrieved_chunks = []

    # 4. Process candidates
    for index, document in enumerate(documents):

        if not document:
            continue

        metadata = (
            metadatas[index]
            if index < len(metadatas)
            else {}
        ) or {}

        distance = (
            distances[index]
            if index < len(distances)
            else None
        )

        chunk_id = (
            ids[index]
            if index < len(ids)
            else None
        )

        if distance is None:
            continue

        similarity = 1.0 - distance

        # 5. Similarity filter
        if distance > distance_threshold:
            continue

        retrieved_chunks.append({
            "chunk_id": chunk_id,
            "text": document,
            "document_id": metadata.get("document_id"),
            "user_id": metadata.get("user_id"),
            "filename": metadata.get("filename"),
            "page_number": metadata.get("page_number"),
            "chunk_index": metadata.get("chunk_index"),
            "distance": distance,
            "similarity": similarity,
        })

    # 6. Remove duplicate chunks
    unique_chunks = []
    seen_texts = set()

    for chunk in retrieved_chunks:

        normalized_text = " ".join(
            chunk["text"].lower().split()
        )

        if normalized_text in seen_texts:
            continue

        seen_texts.add(normalized_text)
        unique_chunks.append(chunk)

    # 7. Sort by relevance
    unique_chunks.sort(
        key=lambda item: item["similarity"],
        reverse=True,
    )

    # 8. Return strongest chunks
    return unique_chunks[:top_k]
