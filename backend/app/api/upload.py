
from pathlib import Path
from typing import List

from fastapi import (
    APIRouter,
    File,
    HTTPException,
    UploadFile,
    Depends,
)
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User

from app.services.document_processor import extract_document_text
from app.services.chunker import create_document_chunks
from app.services.vector_store import (
    add_chunks,
    delete_document_chunks,
)
from app.services.document_store import add_document

from app.utils.file_utils import (
    generate_document_id,
    get_upload_path,
)


MAX_UPLOAD_BYTES = 20 * 1024 * 1024  # 20 MiB per file
UPLOAD_CHUNK_BYTES = 1024 * 1024


router = APIRouter(
    prefix="/api/documents",
    tags=["Documents"],
)


ALLOWED_CONTENT_TYPES = {
    ".pdf": {
        "application/pdf",
        "application/octet-stream",
    },
    ".docx": {
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "application/octet-stream",
    },
    ".txt": {
        "text/plain",
        "application/octet-stream",
    },
}


@router.post("/upload")
async def upload_documents(
    files: List[UploadFile] = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):

    results = []

    for file in files:

        file_path = None
        document_id = None
        vectors_added = False

        try:

            if not file.filename:
                raise HTTPException(
                    status_code=400,
                    detail="File filename is missing.",
                )

            filename = Path(file.filename).name
            extension = Path(filename).suffix.lower()

            # 1. Validate extension.
            if extension not in ALLOWED_CONTENT_TYPES:
                raise HTTPException(
                    status_code=400,
                    detail=(
                        f"Unsupported file format: {filename}. "
                        "Allowed formats: PDF, DOCX and TXT."
                    ),
                )

            # 2. Validate MIME type when provided.
            content_type = (
                file.content_type or ""
            ).lower()

            allowed_types = ALLOWED_CONTENT_TYPES[extension]

            if (
                content_type
                and content_type not in allowed_types
            ):
                raise HTTPException(
                    status_code=400,
                    detail=f"Invalid file type: {filename}",
                )

            document_id = generate_document_id()

            file_path = get_upload_path(
                document_id,
                filename,
            )

            # 3. Save uploaded file with a hard streaming size limit.
            file.file.seek(0)
            file_size = 0
            with open(file_path, "wb") as destination:
                while True:
                    chunk = file.file.read(UPLOAD_CHUNK_BYTES)
                    if not chunk:
                        break
                    file_size += len(chunk)
                    if file_size > MAX_UPLOAD_BYTES:
                        raise HTTPException(
                            status_code=413,
                            detail=f"File exceeds the 20 MiB limit: {filename}",
                        )
                    destination.write(chunk)

            if file_size == 0:
                raise HTTPException(
                    status_code=400,
                    detail=f"Uploaded file is empty: {filename}",
                )

            # Validate common file signatures rather than trusting MIME metadata.
            with open(file_path, "rb") as uploaded:
                header = uploaded.read(8)
            if extension == ".pdf" and not header.startswith(b"%PDF-"):
                raise HTTPException(status_code=400, detail=f"Invalid PDF file: {filename}")
            if extension == ".docx" and not header.startswith(b"PK\\x03\\x04"):
                raise HTTPException(status_code=400, detail=f"Invalid DOCX file: {filename}")

            # 4. Extract document content.
            extracted = extract_document_text(
                file_path
            )

            # 5. Use existing chunking architecture.
            chunks = create_document_chunks(
                document_id=document_id,
                filename=filename,
                pages=extracted["pages"],
                user_id=current_user.id,
                chunk_size=700,
                chunk_overlap=100,
            )

            if not chunks:
                raise ValueError(
                    "No usable text chunks were generated."
                )

            # 6. Store embeddings in existing ChromaDB.
            vector_count = add_chunks(chunks)
            vectors_added = vector_count > 0

            # 7. Store document metadata in SQLite.
            document_data = {
                "document_id": document_id,
                "filename": filename,
                "file_path": str(file_path),
                "file_size_bytes": file_size,
                "page_count": extracted["page_count"],
                "total_characters": extracted["total_characters"],
                "chunk_count": len(chunks),
                "vector_count": vector_count,
                "extraction_mode": extracted["extraction_mode"],
                "ocr_page_count": extracted["ocr_page_count"],
                "text_page_count": extracted["text_page_count"],
                "status": "processed",
            }

            document = add_document(
                document_data=document_data,
                user_id=current_user.id,
                db=db,
            )

            db.commit()
            db.refresh(document)

            results.append({
                "document_id": document.id,
                "filename": document.filename,
                "user_id": document.user_id,
                "page_count": document.page_count,
                "chunk_count": document.chunk_count,
                "vector_count": document.vector_count,
                "extraction_mode": document.extraction_mode,
                "status": document.status,
            })

        except HTTPException:
            db.rollback()

            if document_id and vectors_added:
                delete_document_chunks(document_id)

            if file_path:
                file_path.unlink(missing_ok=True)

            raise

        except Exception as exc:
            db.rollback()

            if document_id and vectors_added:
                delete_document_chunks(document_id)

            if file_path:
                file_path.unlink(missing_ok=True)

            raise HTTPException(
                status_code=500,
                detail=(
                    f"Failed to process {file.filename}. Check the file format and try again."
                ),
            ) from exc

        finally:
            await file.close()

    return {
        "message": "Documents uploaded and indexed successfully.",
        "documents": results,
    }
