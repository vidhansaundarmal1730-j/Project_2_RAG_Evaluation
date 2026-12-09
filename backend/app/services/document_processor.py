
from io import BytesIO
from pathlib import Path

from pypdf import PdfReader

from app.core.config import settings

SUPPORTED_EXTENSIONS = {".pdf", ".txt", ".md"}


def extract_text(filename: str, file_content: bytes) -> str:
    """
    Extract text from PDF, TXT, or Markdown file content.
    """

    extension = Path(filename).suffix.lower()

    if extension not in SUPPORTED_EXTENSIONS:
        raise ValueError(
            f"Unsupported file format: {extension}. "
            "Supported formats are PDF, TXT, and Markdown."
        )

    if not file_content:
        raise ValueError("The uploaded file is empty.")

    if extension == ".pdf":
        text = _extract_pdf_text(file_content)
    else:
        text = _extract_plain_text(file_content)

    text = text.strip()

    if not text:
        raise ValueError(
            "No readable text was found in the uploaded document."
        )

    return text


def _extract_pdf_text(file_content: bytes) -> str:
    """
    Extract text from PDF bytes.
    """

    try:
        reader = PdfReader(BytesIO(file_content))

        if reader.is_encrypted:
            raise ValueError(
                "Encrypted PDF files are not supported."
            )

        extracted_pages = []

        for page in reader.pages:
            page_text = page.extract_text() or ""
            if page_text.strip():
                extracted_pages.append(page_text)

        return "\n\n".join(extracted_pages)

    except ValueError:
        raise
    except Exception as exc:
        raise ValueError(
            "Unable to read the PDF file."
        ) from exc


def _extract_plain_text(file_content: bytes) -> str:
    """
    Decode TXT and Markdown file content.
    """

    try:
        return file_content.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise ValueError(
            "The file must use UTF-8 text encoding."
        ) from exc


def split_text_into_chunks(
    text: str,
    chunk_size: int | None = None,
    chunk_overlap: int | None = None,
) -> list[str]:
    """
    Split text into overlapping chunks.

    Chunk size and overlap default to the application settings.
    """

    if chunk_size is None:
        chunk_size = settings.CHUNK_SIZE

    if chunk_overlap is None:
        chunk_overlap = settings.CHUNK_OVERLAP

    if chunk_size <= 0:
        raise ValueError("Chunk size must be greater than zero.")

    if chunk_overlap < 0:
        raise ValueError("Chunk overlap cannot be negative.")

    if chunk_overlap >= chunk_size:
        raise ValueError(
            "Chunk overlap must be smaller than chunk size."
        )

    text = text.strip()

    if not text:
        return []

    chunks = []
    start = 0
    text_length = len(text)

    while start < text_length:
        end = min(start + chunk_size, text_length)

        if end < text_length:
            minimum_boundary = start + int(chunk_size * 0.7)

            # Prefer splitting at a paragraph or word boundary.
            boundary = max(
                text.rfind("\n", minimum_boundary, end),
                text.rfind(" ", minimum_boundary, end),
            )

            if boundary > start:
                end = boundary

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= text_length:
            break

        next_start = end - chunk_overlap

        # Guarantee forward progress.
        start = max(next_start, start + 1)

    return chunks
