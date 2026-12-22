import re


def clean_text(text: str) -> str:
    """
    Clean text extracted from PDF while preserving
    useful structure such as headings and bullet points.
    """

    if not text:
        return ""

    # Normalize line endings
    text = text.replace("\r\n", "\n")
    text = text.replace("\r", "\n")

    # Remove common PDF encoding artifacts
    text = text.replace("", "")
    text = text.replace("ï", "")
    text = text.replace("§", "")

    # Replace tabs
    text = text.replace("\t", " ")

    # Remove trailing/leading whitespace from lines
    lines = []

    for line in text.split("\n"):
        line = line.strip()

        if line:
            lines.append(line)

    text = "\n".join(lines)

    # Normalize multiple spaces
    text = re.sub(r"[ ]{2,}", " ", text)

    # Normalize excessive blank lines
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()