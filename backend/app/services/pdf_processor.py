from pathlib import Path
from typing import List, Dict, Any
import os
import io

import pymupdf
import pytesseract

from PIL import Image


# ==========================================================
# OCR CONFIGURATION
# ==========================================================

OCR_ENABLED = os.getenv(
    "OCR_ENABLED",
    "true",
).lower() == "true"


OCR_LANGUAGE = os.getenv(
    "OCR_LANGUAGE",
    "eng",
)


OCR_DPI = int(
    os.getenv(
        "OCR_DPI",
        "150",
    )
)


OCR_MIN_TEXT_LENGTH = int(
    os.getenv(
        "OCR_MIN_TEXT_LENGTH",
        "30",
    )
)


TESSERACT_CMD = os.getenv(
    "TESSERACT_CMD",
    "",
).strip()


# ==========================================================
# Configure Tesseract for installed and development modes
# ==========================================================

import sys

if TESSERACT_CMD:
    pytesseract.pytesseract.tesseract_cmd = TESSERACT_CMD

elif getattr(sys, "frozen", False):
    bundled_tesseract = (
        Path(sys._MEIPASS) / "tesseract" / "tesseract.exe"
    )

    pytesseract.pytesseract.tesseract_cmd = str(
        bundled_tesseract
    )

# ==========================================================
# Check OCR availability
# ==========================================================

def is_ocr_available() -> bool:
    """
    Check whether Tesseract OCR is available.
    """

    if not OCR_ENABLED:
        return False

    try:

        pytesseract.get_tesseract_version()

        return True

    except Exception:

        return False


# ==========================================================
# OCR PAGE
# ==========================================================


def ocr_page(page) -> str:
    """
    Convert one PDF page to an image and run OCR.
    Release temporary image resources after processing.
    """

    zoom = OCR_DPI / 72

    matrix = pymupdf.Matrix(
        zoom,
        zoom,
    )

    pixmap = page.get_pixmap(
        matrix=matrix,
        alpha=False,
    )

    image_bytes = pixmap.tobytes("png")

    image = None

    try:
        with Image.open(io.BytesIO(image_bytes)) as source:
            image = source.convert("RGB")

        text = pytesseract.image_to_string(
            image,
            lang=OCR_LANGUAGE,
        )

        return text.strip()

    finally:
        if image is not None:
            image.close()

        del image_bytes
        del pixmap



# ==========================================================
# EXTRACT PDF TEXT
# ==========================================================

def extract_pdf_text(
    file_path: Path,
) -> Dict[str, Any]:
    """
    Extract text from a PDF.

    Normal PDFs:
        PyMuPDF text extraction

    Scanned PDFs:
        Tesseract OCR

    Mixed PDFs:
        PyMuPDF + OCR page by page
    """

    pages: List[Dict[str, Any]] = []

    ocr_pages = []

    text_pages = []

    try:

        document = pymupdf.open(
            file_path
        )

        if document.page_count == 0:

            raise ValueError(
                "PDF contains no pages."
            )

        # --------------------------------------------------
        # Check OCR availability only when necessary
        # --------------------------------------------------

        ocr_available = is_ocr_available()

        for page_number, page in enumerate(
            document,
            start=1,
        ):

            # --------------------------------------------------
            # 1. Normal PDF text extraction
            # --------------------------------------------------

            extracted_text = (
                page.get_text(
                    "text"
                ).strip()
            )

            # --------------------------------------------------
            # 2. Decide whether OCR is necessary
            # --------------------------------------------------

            if (
                len(extracted_text)
                >= OCR_MIN_TEXT_LENGTH
            ):

                final_text = extracted_text

                extraction_method = (
                    "text"
                )

                text_pages.append(
                    page_number
                )

            else:

                # --------------------------------------------------
                # Scanned/image page
                # --------------------------------------------------

                if not ocr_available:

                    raise RuntimeError(
                        (
                            "This PDF appears to contain "
                            "scanned/image pages, but Tesseract "
                            "OCR is not available. "
                            "Install Tesseract OCR and try again."
                        )
                    )

                try:

                    ocr_text = ocr_page(
                        page
                    )

                    final_text = (
                        ocr_text.strip()
                    )

                    extraction_method = (
                        "ocr"
                    )

                    ocr_pages.append(
                        page_number
                    )

                except Exception as exc:

                    raise RuntimeError(
                        (
                            f"OCR failed on page "
                            f"{page_number}: "
                            f"{str(exc)}"
                        )
                    ) from exc

            # --------------------------------------------------
            # 3. Store page information
            # --------------------------------------------------

            pages.append(
                {
                    "page_number": page_number,
                    "text": final_text,
                    "character_count": len(
                        final_text
                    ),
                    "extraction_method": (
                        extraction_method
                    ),
                }
            )

        document.close()

        # ------------------------------------------------------
        # Calculate statistics
        # ------------------------------------------------------

        total_characters = sum(
            page["character_count"]
            for page in pages
        )

        pages_with_text = len(
            text_pages
        )

        pages_with_ocr = len(
            ocr_pages
        )

        if pages_with_ocr == 0:

            extraction_mode = (
                "text"
            )

        elif pages_with_text == 0:

            extraction_mode = (
                "ocr"
            )

        else:

            extraction_mode = (
                "mixed"
            )

        return {
            "page_count": len(pages),

            "total_characters": (
                total_characters
            ),

            "pages": pages,

            "ocr_pages": ocr_pages,

            "ocr_page_count": (
                pages_with_ocr
            ),

            "text_page_count": (
                pages_with_text
            ),

            "extraction_mode": (
                extraction_mode
            ),
        }

    except ValueError:
        raise

    except RuntimeError:
        raise

    except Exception as exc:

        raise ValueError(
            f"Unable to process PDF: {exc}"
        ) from exc