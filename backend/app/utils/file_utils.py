
from pathlib import Path
from uuid import uuid4

from app.core.paths import UPLOAD_DIR


def generate_document_id() -> str:
    return uuid4().hex


def get_upload_path(document_id: str, filename: str) -> Path:
    safe_filename = Path(filename).name
    return UPLOAD_DIR / f"{document_id}_{safe_filename}"
