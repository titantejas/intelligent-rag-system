
import re
from typing import Any

import numpy as np

from app.services.embeddings import get_embedding_model


NO_ANSWER = (
    "I could not find the answer in the uploaded documents."
)


def split_into_sentences(text: str) -> list[str]:
    """Split text into meaningful sentences."""

    if not text:
        return []

    sentences = re.split(
        r"(?<=[.!?])\s+|\n+",
        text.strip(),
    )

    return [
        sentence.strip()
        for sentence in sentences
        if len(sentence.strip()) > 10
    ]


def similarity_percentage(score: float) -> float:
    """
    Convert cosine similarity into a displayed
    semantic similarity percentage.

    This is NOT factual accuracy.
    """

    return round(
        max(0.0, min(1.0, float(score))) * 100,
        2,
    )


def evaluate_answer(
    question: str,
    answer: str,
    context: str,
) -> dict[str, Any]:
    """
    Evaluate an answer against the retrieved RAG context.

    Metrics:
    1. Relevance: question-answer similarity.
    2. Groundedness: answer-context sentence similarity.
    3. Context coverage: context-answer sentence similarity.

    These are heuristic semantic metrics, not factual verification.
    """

    if (
        not question.strip()
        or not answer.strip()
        or not context.strip()
        or answer.strip() == NO_ANSWER
    ):
        return {
            "relevance_score": 0.0,
            "groundedness_score": 0.0,
            "context_coverage_score": 0.0,
            "overall_score": 0.0,
            "evaluation_method": "semantic_similarity_heuristic",
        }

    answer_sentences = split_into_sentences(answer)
    context_sentences = split_into_sentences(context)

    if not answer_sentences or not context_sentences:
        return {
            "relevance_score": 0.0,
            "groundedness_score": 0.0,
            "context_coverage_score": 0.0,
            "overall_score": 0.0,
            "evaluation_method": "semantic_similarity_heuristic",
        }

    model = get_embedding_model()

    # Encode all text using the existing cached embedding model.
    texts = [
        question,
        answer,
        *answer_sentences,
        *context_sentences,
    ]

    embeddings = model.encode(
        texts,
        normalize_embeddings=True,
        show_progress_bar=False,
    )

    question_vector = embeddings[0]
    answer_vector = embeddings[1]

    answer_vectors = embeddings[
        2:2 + len(answer_sentences)
    ]

    context_vectors = embeddings[
        2 + len(answer_sentences):
    ]

    # 1. Question-answer relevance.
    relevance = float(
        np.dot(question_vector, answer_vector)
    )

    # 2. Answer sentence support from document context.
    answer_context_similarity = np.matmul(
        answer_vectors,
        context_vectors.T,
    )

    groundedness = float(
        np.mean(
            np.max(answer_context_similarity, axis=1)
        )
    )

    # 3. Retrieved context represented in the answer.
    context_answer_similarity = np.matmul(
        context_vectors,
        answer_vectors.T,
    )

    context_coverage = float(
        np.mean(
            np.max(context_answer_similarity, axis=1)
        )
    )

    relevance_score = similarity_percentage(relevance)
    groundedness_score = similarity_percentage(groundedness)
    context_coverage_score = similarity_percentage(
        context_coverage
    )

    # Weighted semantic evaluation.
    overall_score = (
        relevance_score * 0.30
        + groundedness_score * 0.45
        + context_coverage_score * 0.25
    )

    return {
        "relevance_score": relevance_score,
        "groundedness_score": groundedness_score,
        "context_coverage_score": context_coverage_score,
        "overall_score": round(overall_score, 2),
        "evaluation_method": "semantic_similarity_heuristic",
    }
