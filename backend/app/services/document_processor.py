
from pathlib import Path
from typing import Any, Dict

from docx import Document
from docx.table import Table
from docx.text.paragraph import Paragraph
from docx.oxml.text.paragraph import CT_P
from docx.oxml.table import CT_Tbl

from app.services.pdf_processor import extract_pdf_text


def _extract_docx_text(file_path: Path) -> Dict[str, Any]:
    """
    Extract paragraphs and tables from DOCX.
    Preserve their order in the document.
    """

    try:
        document = Document(str(file_path))
        content = []

        for block in document.element.body.iterchildren():

            if isinstance(block, CT_P):
                paragraph = Paragraph(block, document)
                text = paragraph.text.strip()

                if text:
                    content.append(text)

            elif isinstance(block, CT_Tbl):
                table = Table(block, document)

                for row in table.rows:
                    cells = [
                        cell.text.strip().replace("\n", " ")
                        for cell in row.cells
                    ]

                    if any(cells):
                        content.append(" | ".join(cells))

        extracted_text = "\n".join(content).strip()

        if not extracted_text:
            raise ValueError(
                "DOCX file contains no extractable text."
            )

        return _build_text_result(extracted_text)

    except ValueError:
        raise

    except Exception as exc:
        raise ValueError(
            f"Unable to process DOCX file: {exc}"
        ) from exc


def _extract_txt_text(file_path: Path) -> Dict[str, Any]:
    """
    Extract text from TXT using common encodings.
    """

    encodings = [
        "utf-8-sig",
        "utf-16",
        "cp1252",
    ]

    extracted_text = None

    for encoding in encodings:
        try:
            extracted_text = file_path.read_text(
                encoding=encoding
            )
            break

        except UnicodeDecodeError:
            continue

    if extracted_text is None:
        raise ValueError(
            "Unable to decode TXT file. "
            "Please save it as UTF-8 and upload again."
        )

    extracted_text = extracted_text.strip()

    if not extracted_text:
        raise ValueError(
            "TXT file contains no extractable text."
        )

    return _build_text_result(extracted_text)


def _build_text_result(text: str) -> Dict[str, Any]:
    """
    Convert DOCX/TXT text into the same result
    structure used by the existing PDF processor.
    """

    return {
        "page_count": 1,
        "total_characters": len(text),
        "pages": [
            {
                "page_number": 1,
                "text": text,
                "character_count": len(text),
                "extraction_method": "text",
            }
        ],
        "ocr_pages": [],
        "ocr_page_count": 0,
        "text_page_count": 1,
        "extraction_mode": "text",
    }


def extract_document_text(
    file_path: Path,
) -> Dict[str, Any]:
    """
    Route document extraction based on file extension.
    """

    extension = file_path.suffix.lower()

    if extension == ".pdf":
        return extract_pdf_text(file_path)

    if extension == ".docx":
        return _extract_docx_text(file_path)

    if extension == ".txt":
        return _extract_txt_text(file_path)

    raise ValueError(
        f"Unsupported document format: {extension}"
    )
