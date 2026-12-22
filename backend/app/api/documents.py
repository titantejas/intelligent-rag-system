
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User

from app.services.document_store import (
    get_documents,
    get_document,
    delete_document_record,
)

from app.services.vector_store import delete_document_chunks
from app.utils.file_utils import get_upload_path


router = APIRouter(
    prefix="/api/documents",
    tags=["Documents"],
)


def get_owner_filter(current_user: User):
    return None if current_user.role == "admin" else current_user.id


@router.get("")
async def list_documents(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):

    owner_filter = get_owner_filter(current_user)

    documents = get_documents(
        db=db,
        user_id=owner_filter,
    )

    return {
        "count": len(documents),
        "documents": [
            {
                "document_id": document.id,
                "user_id": document.user_id,
                "filename": document.filename,
                "file_size_bytes": document.file_size_bytes,
                "page_count": document.page_count,
                "total_characters": document.total_characters,
                "chunk_count": document.chunk_count,
                "vector_count": document.vector_count,
                "extraction_mode": document.extraction_mode,
                "ocr_page_count": document.ocr_page_count,
                "text_page_count": document.text_page_count,
                "status": document.status,
                "uploaded_at": document.uploaded_at,
            }
            for document in documents
        ],
    }


@router.get("/{document_id}")
async def get_document_details(
    document_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):

    document = get_document(
        document_id=document_id,
        db=db,
        user_id=get_owner_filter(current_user),
    )

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found or access denied.",
        )

    return {
        "document_id": document.id,
        "user_id": document.user_id,
        "filename": document.filename,
        "page_count": document.page_count,
        "chunk_count": document.chunk_count,
        "extraction_mode": document.extraction_mode,
        "status": document.status,
    }


@router.delete("/{document_id}")
async def delete_document(
    document_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):

    document = get_document(
        document_id=document_id,
        db=db,
        user_id=get_owner_filter(current_user),
    )

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found or access denied.",
        )

    filename = document.filename

    file_path = get_upload_path(
        document_id,
        filename,
    )

    try:
        # Remove associated vectors
        deleted_vectors = delete_document_chunks(document_id)

        # Remove physical PDF
        file_deleted = False

        if file_path.exists():
            file_path.unlink()
            file_deleted = True

        # Remove SQL record
        delete_document_record(
            document_id=document_id,
            db=db,
        )

        db.commit()

        return {
            "message": "Document deleted successfully.",
            "filename": filename,
            "deleted_vectors": deleted_vectors,
            "file_deleted": file_deleted,
        }

    except Exception as exc:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"Document deletion failed: {str(exc)}",
        ) from exc
