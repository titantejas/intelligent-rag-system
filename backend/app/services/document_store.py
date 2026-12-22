
from typing import Any, Dict, List, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.document import Document


def add_document(
    document_data: Dict[str, Any],
    user_id: int,
    db: Session,
) -> Document:
    """
    Add a document to SQLite and assign its owner.
    """

    document = Document(
        id=document_data["document_id"],
        user_id=user_id,
        filename=document_data["filename"],
        file_path=document_data["file_path"],
        file_size_bytes=document_data["file_size_bytes"],
        page_count=document_data["page_count"],
        total_characters=document_data["total_characters"],
        chunk_count=document_data["chunk_count"],
        vector_count=document_data["vector_count"],
        extraction_mode=document_data.get(
            "extraction_mode", "text"
        ),
        ocr_page_count=document_data.get(
            "ocr_page_count", 0
        ),
        text_page_count=document_data.get(
            "text_page_count", 0
        ),
        status=document_data.get(
            "status", "processed"
        ),
    )

    db.add(document)
    db.flush()

    return document


def get_documents(
    db: Session,
    user_id: Optional[int] = None,
) -> List[Document]:
    """
    Get documents.

    user_id=None:
        Return all documents (Admin).

    user_id=<ID>:
        Return only documents owned by that user.
    """

    statement = select(Document)

    if user_id is not None:
        statement = statement.where(
            Document.user_id == user_id
        )

    statement = statement.order_by(
        Document.uploaded_at.desc()
    )

    return list(db.scalars(statement).all())


def get_document(
    document_id: str,
    db: Session,
    user_id: Optional[int] = None,
) -> Optional[Document]:
    """
    Find a document by ID.

    If user_id is supplied, enforce document ownership.
    """

    statement = select(Document).where(
        Document.id == document_id
    )

    if user_id is not None:
        statement = statement.where(
            Document.user_id == user_id
        )

    return db.scalar(statement)


def delete_document_record(
    document_id: str,
    db: Session,
) -> bool:
    """
    Delete a document record from SQLite.
    """

    document = db.get(Document, document_id)

    if document is None:
        return False

    db.delete(document)
    db.flush()

    return True
