"""Unit tests for the document parsing service."""

import io

import pytest
from docx import Document

from app.core.exceptions import (
    EmptyDocumentError,
    UnsupportedFileTypeError,
)
from app.services.document_service import extract_text


def test_extract_txt() -> None:
    text = extract_text("contract.txt", "Cláusula primera.".encode())
    assert "Cláusula primera." in text


def test_extract_docx() -> None:
    document = Document()
    document.add_paragraph("Obligación de pago.")
    buffer = io.BytesIO()
    document.save(buffer)
    text = extract_text("contract.docx", buffer.getvalue())
    assert "Obligación de pago." in text


def test_unsupported_extension_raises() -> None:
    with pytest.raises(UnsupportedFileTypeError):
        extract_text("contract.exe", b"data")


def test_empty_document_raises() -> None:
    with pytest.raises(EmptyDocumentError):
        extract_text("contract.txt", b"   \n  ")
