import re
from typing import List, Dict, Any

from app.services.text_cleaner import clean_text


DEFAULT_CHUNK_SIZE = 700
DEFAULT_CHUNK_OVERLAP = 100


def split_long_unit(
    text: str,
    chunk_size: int,
) -> List[str]:
    """
    Split an oversized paragraph into smaller
    word-aware pieces.
    """

    words = text.split()

    chunks = []

    current_words = []
    current_length = 0

    for word in words:

        word_length = len(word)

        additional_length = (
            word_length
            if not current_words
            else word_length + 1
        )

        if (
            current_length + additional_length
            <= chunk_size
        ):

            current_words.append(word)

            current_length += additional_length

        else:

            if current_words:

                chunks.append(
                    " ".join(current_words)
                )

            # Handle extremely long words
            if len(word) > chunk_size:

                start = 0

                while start < len(word):

                    chunks.append(
                        word[
                            start:
                            start + chunk_size
                        ]
                    )

                    start += chunk_size

                current_words = []
                current_length = 0

            else:

                current_words = [word]
                current_length = len(word)

    if current_words:

        chunks.append(
            " ".join(current_words)
        )

    return chunks


def chunk_page_text(
    text: str,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    chunk_overlap: int = DEFAULT_CHUNK_OVERLAP,
) -> List[str]:
    """
    Create semantic, paragraph-aware chunks.

    Strategy:

    1. Clean text
    2. Split into paragraphs/lines
    3. Keep paragraphs together when possible
    4. Split oversized paragraphs
    5. Apply overlap between chunks
    """

    if not text:
        return []

    if chunk_overlap >= chunk_size:

        raise ValueError(
            "chunk_overlap must be smaller "
            "than chunk_size."
        )

    text = clean_text(text)

    if not text:
        return []

    # ------------------------------------------------------
    # Split into logical units
    # ------------------------------------------------------

    units = [
        unit.strip()
        for unit in re.split(
            r"\n\s*\n+|\n+",
            text,
        )
        if unit.strip()
    ]

    # ------------------------------------------------------
    # Split oversized units
    # ------------------------------------------------------

    processed_units = []

    for unit in units:

        if len(unit) <= chunk_size:

            processed_units.append(unit)

        else:

            processed_units.extend(
                split_long_unit(
                    unit,
                    chunk_size,
                )
            )

    # ------------------------------------------------------
    # Build chunks
    # ------------------------------------------------------

    chunks = []

    current_units = []

    current_length = 0

    for unit in processed_units:

        unit_length = len(unit)

        separator_length = (
            1
            if current_units
            else 0
        )

        candidate_length = (
            current_length
            + separator_length
            + unit_length
        )

        # --------------------------------------------------
        # Unit fits in current chunk
        # --------------------------------------------------

        if (
            candidate_length
            <= chunk_size
        ):

            current_units.append(unit)

            current_length = (
                candidate_length
            )

            continue

        # --------------------------------------------------
        # Save current chunk
        # --------------------------------------------------

        if current_units:

            chunks.append(
                "\n".join(
                    current_units
                ).strip()
            )

        # --------------------------------------------------
        # Build overlap
        # --------------------------------------------------

        overlap_units = []

        overlap_length = 0

        for previous in reversed(
            current_units
        ):

            previous_length = len(
                previous
            )

            extra_length = (
                previous_length
                if not overlap_units
                else previous_length + 1
            )

            if (
                overlap_length
                + extra_length
                > chunk_overlap
            ):
                break

            overlap_units.insert(
                0,
                previous,
            )

            overlap_length += extra_length

        # --------------------------------------------------
        # Start next chunk
        # --------------------------------------------------

        current_units = (
            overlap_units
            + [unit]
        )

        current_length = sum(
            len(item)
            for item in current_units
        ) + max(
            0,
            len(current_units) - 1
        )

        # --------------------------------------------------
        # Safety fallback
        # --------------------------------------------------

        if current_length > chunk_size:

            current_units = [unit]

            current_length = len(unit)

    # ------------------------------------------------------
    # Add final chunk
    # ------------------------------------------------------

    if current_units:

        chunks.append(
            "\n".join(
                current_units
            ).strip()
        )

    return chunks


def create_document_chunks(
    document_id: str,
    filename: str,
    pages: List[Dict[str, Any]],
    user_id: int | None = None,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    chunk_overlap: int = DEFAULT_CHUNK_OVERLAP,
) -> List[Dict[str, Any]]:
    """
    Create chunks for every page while preserving
    document and page metadata.
    """

    all_chunks = []

    for page in pages:

        page_number = page[
            "page_number"
        ]

        raw_text = page[
            "text"
        ]

        cleaned_text = clean_text(
            raw_text
        )

        chunks = chunk_page_text(
            cleaned_text,
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
        )

        for index, chunk_text in enumerate(
            chunks,
            start=1,
        ):

            chunk_id = (
                f"{document_id}"
                f"_p{page_number}"
                f"_c{index}"
            )

            all_chunks.append(
                {
                    "chunk_id": chunk_id,
                    "document_id": document_id,
                    "filename": filename,
                    "page_number": page_number,
                    "chunk_index": index,
                    "text": chunk_text,
                    "user_id": user_id,
                    "character_count": len(
                        chunk_text
                    ),
                }
            )

    return all_chunks