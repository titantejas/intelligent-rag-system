
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User

from app.schemas.query import QueryRequest, QueryResponse
from app.services.rag_pipeline import run_rag
from app.services.document_store import get_documents, get_document


router = APIRouter(prefix="/api", tags=["Query"])


@router.post("/query", response_model=QueryResponse)
async def query_documents(
    request: QueryRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):

    question = request.question.strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty.",
        )

    # Admin searches all users.
    # Normal users search only their own documents.
    owner_filter = (
        None if current_user.role == "admin"
        else current_user.id
    )

    documents = get_documents(
        db=db,
        user_id=owner_filter,
    )

    if not documents:
        raise HTTPException(
            status_code=400,
            detail="No accessible documents found. Please upload a PDF first.",
        )

    if request.document_id:
        selected_document = get_document(
            document_id=request.document_id,
            db=db,
            user_id=owner_filter,
        )

        if selected_document is None:
            raise HTTPException(
                status_code=404,
                detail="Document not found or access denied.",
            )

    result = run_rag(
        question=question,
        top_k=request.top_k,
        document_id=request.document_id,
        similarity_threshold=request.similarity_threshold,
        user_id=owner_filter,
    )

    return result
