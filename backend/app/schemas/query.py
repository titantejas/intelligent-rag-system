from pydantic import BaseModel, Field, field_validator


class QueryRequest(BaseModel):
    """
    Request model for RAG queries.
    """

    question: str = Field(
        ...,
        min_length=1,
        max_length=1000,
        description="Question to ask about the uploaded documents",
    )

    top_k: int = Field(
        default=5,
        ge=1,
        le=10,
        description="Number of relevant document chunks to retrieve",
    )

    document_id: str | None = Field(
        default=None,
        description="Optional document ID. If provided, search only this PDF.",
    )

    similarity_threshold: float = Field(
        default=0.50,
        ge=0.0,
        le=1.0,
        description="Minimum semantic similarity required for a chunk",
    )

    @field_validator("question")
    @classmethod
    def validate_question(cls, value: str) -> str:
        """
        Clean and validate the question.
        """

        value = value.strip()

        if not value:
            raise ValueError(
                "Question cannot be empty."
            )

        return value


class SourceCitation(BaseModel):
    """
    Information about a retrieved document chunk.
    """

    filename: str

    page_number: int

    chunk_index: int

    similarity: float | None = None

    distance: float | None = None

class EvaluationMetrics(BaseModel):
    relevance_score: float
    groundedness_score: float
    context_coverage_score: float
    overall_score: float
    evaluation_method: str

class ModelAnswer(BaseModel):
    model_name: str
    model_id: str
    answer: str | None = None
    response_time_seconds: float
    status: str
    error: str | None = None
    evaluation: EvaluationMetrics | None = None


class QueryResponse(BaseModel):
    question: str
    answer: str
    model_answers: list[ModelAnswer] = []
    sources: list[SourceCitation]
    retrieved_chunks: int
    document_id: str | None = None

