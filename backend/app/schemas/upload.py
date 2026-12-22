from pydantic import BaseModel
from typing import List


class UploadedDocument(BaseModel):
    document_id: str
    filename: str
    pages: int
    characters: int
    status: str


class UploadResponse(BaseModel):
    message: str
    documents: List[UploadedDocument]