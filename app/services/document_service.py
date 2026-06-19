"""Document parsing service: extract clean text from uploaded contracts."""

import io

from app.core.exceptions import (
    DocumentParsingError,
    EmptyDocumentError,
    UnsupportedFileTypeError,
)
from app.core.logging import get_logger

logger = get_logger(__name__)

_PDF_EXTENSIONS = {".pdf"}
_DOCX_EXTENSIONS = {".docx"}
_TXT_EXTENSIONS = {".txt", ".md"}


def _extension(filename: str) -> str:
    _, _, ext = filename.lower().rpartition(".")
    return f".{ext}" if ext else ""


def _extract_pdf(data: bytes) -> str:
    from pypdf import PdfReader

    reader = PdfReader(io.BytesIO(data))
    return "\n".join(page.extract_text() or "" for page in reader.pages)


def _extract_docx(data: bytes) -> str:
    from docx import Document

    document = Document(io.BytesIO(data))
    return "\n".join(paragraph.text for paragraph in document.paragraphs)


def _extract_txt(data: bytes) -> str:
    return data.decode("utf-8", errors="replace")


def extract_text(filename: str, data: bytes) -> str:
    """Extract and normalize text from a contract file.

    Raises:
        UnsupportedFileTypeError: if the extension is not supported.
        DocumentParsingError: if extraction fails.
        EmptyDocumentError: if no usable text is found.
    """
    extension = _extension(filename)

    try:
        if extension in _PDF_EXTENSIONS:
            text = _extract_pdf(data)
        elif extension in _DOCX_EXTENSIONS:
            text = _extract_docx(data)
        elif extension in _TXT_EXTENSIONS:
            text = _extract_txt(data)
        else:
            raise UnsupportedFileTypeError(
                f"Unsupported file type '{extension or 'unknown'}'. "
                "Supported: .pdf, .docx, .txt, .md."
            )
    except UnsupportedFileTypeError:
        raise
    except Exception as exc:  # noqa: BLE001 - normalized into a domain error
        logger.exception("document_parsing_failed", extra={"filename": filename})
        raise DocumentParsingError() from exc

    cleaned = text.strip()
    if not cleaned:
        raise EmptyDocumentError()
    return cleaned
