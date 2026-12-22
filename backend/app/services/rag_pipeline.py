
from typing import Any, Dict, List

from app.services.retriever import retrieve_relevant_chunks
from app.services.multi_llm import generate_multi_model_answers
from app.services.answer_evaluator import evaluate_answer


NO_ANSWER = (
    "I could not find the answer in the uploaded documents."
)


def build_context(
    chunks: List[Dict[str, Any]],
) -> str:

    context_parts = []

    for index, chunk in enumerate(chunks, start=1):

        filename = chunk.get("filename", "Unknown")
        page_number = chunk.get("page_number", "Unknown")
        chunk_index = chunk.get("chunk_index", "Unknown")
        similarity = chunk.get("similarity", 0)
        text = chunk.get("text", "")

        context_parts.append(
            f"""
--------------------------------------------------
SOURCE {index}
--------------------------------------------------
Document: {filename}
Page: {page_number}
Chunk: {chunk_index}
Relevance: {similarity:.3f}

CONTENT:
{text}
"""
        )

    return "\n".join(context_parts)


def build_sources(
    chunks: List[Dict[str, Any]],
) -> List[Dict[str, Any]]:

    sources = []

    for chunk in chunks:

        sources.append({
            "filename": chunk.get("filename"),
            "page_number": chunk.get("page_number"),
            "chunk_index": chunk.get("chunk_index"),
            "distance": chunk.get("distance"),
            "similarity": chunk.get("similarity"),
        })

    return sources


def run_rag(
    question: str,
    top_k: int = 5,
    document_id: str | None = None,
    similarity_threshold: float = 0.50,
    user_id: int | None = None,
) -> Dict[str, Any]:

    question = question.strip()

    if not question:
        return {
            "question": question,
            "answer": NO_ANSWER,
            "model_answers": [],
            "sources": [],
            "retrieved_chunks": 0,
            "document_id": document_id,
        }

    # 1. Retrieve user-authorized document chunks.
    chunks = retrieve_relevant_chunks(
        query=question,
        top_k=top_k,
        document_id=document_id,
        user_id=user_id,
        distance_threshold=similarity_threshold,
    )

    # 2. Stop if no relevant context is found.
    if not chunks:
        return {
            "question": question,
            "answer": NO_ANSWER,
            "model_answers": [],
            "sources": [],
            "retrieved_chunks": 0,
            "document_id": document_id,
        }

    # 3. Build shared context for all models.
    context = build_context(chunks)

    # 4. Generate answers using all three models.
    model_answers = generate_multi_model_answers(
        question=question,
        context=context,
    )

    # 5. Evaluate each successful model answer.
    for item in model_answers:

        if (
            item["status"] == "success"
            and item["answer"]
        ):

            try:
                item["evaluation"] = evaluate_answer(
                    question=question,
                    answer=item["answer"],
                    context=context,
                )

            except Exception as error:

                print(
                    f"Evaluation failed for "
                    f"{item['model_name']}: {error}"
                )

                item["evaluation"] = None

        else:
            item["evaluation"] = None

    # 6. Keep the legacy answer field for compatibility.
    successful_answers = [
        item for item in model_answers
        if item["status"] == "success"
    ]

    answer = (
        successful_answers[0]["answer"]
        if successful_answers
        else NO_ANSWER
    )

    # 7. Build source citations.
    sources = build_sources(chunks)

    return {
        "question": question,
        "answer": answer,
        "model_answers": model_answers,
        "sources": sources,
        "retrieved_chunks": len(chunks),
        "document_id": document_id,
    }
