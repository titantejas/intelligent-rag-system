
import os
from typing import List, Dict, Any

import chromadb

from app.core.paths import CHROMA_DIR
from app.services.embeddings import generate_embeddings


# ==========================================================
# CHROMADB CONFIGURATION
# ==========================================================

client = chromadb.PersistentClient(
    path=str(CHROMA_DIR)
)

collection = client.get_or_create_collection(
    name="pdf_chunks",
    metadata={
        "hnsw:space": "cosine"
    },
)

VECTOR_BATCH_SIZE = max(
    1,
    int(os.getenv("VECTOR_BATCH_SIZE", "8"))
)


# ==========================================================
# ADD DOCUMENT CHUNKS
# ==========================================================

def add_chunks(chunks: List[Dict[str, Any]]) -> int:
    """
    Generate embeddings and insert document chunks
    into ChromaDB in smaller batches.

    Preserves user ownership and document metadata.
    Removes partially inserted vectors if processing fails.
    """

    if not chunks:
        return 0

    # Validate ownership before inserting vectors.
    for chunk in chunks:
        if chunk.get("user_id") is None:
            raise ValueError(
                "Every document chunk must have a valid user_id."
            )

    # Ensure all chunks belong to one document.
    document_ids = {
        chunk["document_id"]
        for chunk in chunks
    }

    if len(document_ids) != 1:
        raise ValueError(
            "All chunks must belong to the same document."
        )

    document_id = next(iter(document_ids))

    total_added = 0

    print(
        f"Adding {len(chunks)} chunks in batches "
        f"of {VECTOR_BATCH_SIZE}..."
    )

    try:
        for start in range(
            0,
            len(chunks),
            VECTOR_BATCH_SIZE,
        ):

            batch = chunks[
                start:start + VECTOR_BATCH_SIZE
            ]

            texts = [
                chunk["text"]
                for chunk in batch
            ]

            ids = [
                chunk["chunk_id"]
                for chunk in batch
            ]

            metadatas = [
                {
                    "user_id": chunk["user_id"],
                    "document_id": chunk["document_id"],
                    "filename": chunk["filename"],
                    "page_number": chunk["page_number"],
                    "chunk_index": chunk["chunk_index"],
                }
                for chunk in batch
            ]

            print(
                f"Generating embeddings for batch "
                f"{start // VECTOR_BATCH_SIZE + 1}..."
            )

            embeddings = generate_embeddings(texts)

            if len(embeddings) != len(batch):
                raise ValueError(
                    "Embedding count does not match chunk count."
                )

            collection.add(
                ids=ids,
                embeddings=embeddings,
                documents=texts,
                metadatas=metadatas,
            )

            total_added += len(embeddings)

            print(
                f"Stored {total_added}/{len(chunks)} vectors."
            )

            # Release temporary batch references.
            del embeddings
            del texts
            del ids
            del metadatas
            del batch

        print(
            f"Successfully stored {total_added} vectors."
        )

        return total_added

    except Exception:
        print(
            f"Batch insertion failed for document {document_id}. "
            "Removing partially inserted vectors..."
        )

        try:
            collection.delete(
                where={
                    "document_id": document_id
                }
            )

            print(
                f"Partial vectors removed for {document_id}."
            )

        except Exception as cleanup_error:
            print(
                f"WARNING: Vector cleanup failed: {cleanup_error}"
            )

        raise


# ==========================================================
# SEARCH SIMILAR DOCUMENT CHUNKS
# ==========================================================

def search_similar_chunks(
    query: str,
    top_k: int = 5,
    document_id: str | None = None,
    user_id: int | None = None,
) -> Dict[str, Any]:
    """
    Search ChromaDB using the same embedding provider
    used during document indexing.

    Preserves user-level and document-level filtering.
    """

    if not query or not query.strip():
        raise ValueError(
            "Search query cannot be empty."
        )

    query_embedding = generate_embeddings(
        [query.strip()]
    )[0]

    query_kwargs = {
        "query_embeddings": [query_embedding],
        "n_results": top_k,
    }

    conditions = []

    if user_id is not None:
        conditions.append(
            {"user_id": user_id}
        )

    if document_id is not None:
        conditions.append(
            {"document_id": document_id}
        )

    if len(conditions) == 1:
        query_kwargs["where"] = conditions[0]

    elif len(conditions) > 1:
        query_kwargs["where"] = {
            "$and": conditions
        }

    return collection.query(
        **query_kwargs
    )


# ==========================================================
# COLLECTION COUNT
# ==========================================================

def get_collection_count() -> int:
    """
    Return the total number of vectors in ChromaDB.
    """

    return collection.count()


# ==========================================================
# DELETE DOCUMENT VECTORS
# ==========================================================

def delete_document_chunks(
    document_id: str,
) -> int:
    """
    Delete all ChromaDB vectors belonging to a document.
    """

    results = collection.get(
        where={
            "document_id": document_id
        },
        include=[],
    )

    ids = results.get(
        "ids",
        []
    )

    if not ids:
        return 0

    collection.delete(
        ids=ids
    )

    print(
        f"Deleted {len(ids)} vectors "
        f"for document {document_id}."
    )

    return len(ids)
