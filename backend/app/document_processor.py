from pathlib import Path

from docx import Document
from docx.document import Document as DocumentObject
from docx.table import Table
from docx.text.paragraph import Paragraph
from docx.oxml.table import CT_Tbl
from docx.oxml.text.paragraph import CT_P


SUPPORTED_EXTENSIONS = {".pdf", ".docx"}


def iter_document_blocks(document):
    """Iterate through paragraphs and tables in document order."""
    body = document.element.body

    for child in body.iterchildren():
        if isinstance(child, CT_P):
            yield Paragraph(child, document)
        elif isinstance(child, CT_Tbl):
            yield Table(child, document)


def extract_pdf_content(file_path: str) -> tuple[str, list]:
    """Extract PDF text while retaining page-level source locations."""
    from pypdf import PdfReader

    reader = PdfReader(file_path)
    pages = []
    source_segments = []

    for page_number, page in enumerate(reader.pages, start=1):
        page_text = page.extract_text() or ""
        pages.append(f"[Page {page_number}]\n{page_text}")

        if page_text.strip():
            source_segments.append({
                "source_type": "pdf_page",
                "page_number": page_number,
                "text": page_text,
            })

    return "\n\n".join(pages).strip(), source_segments


def extract_docx_content(file_path: str) -> tuple[str, list]:
    """Extract DOCX paragraphs and tables with source locations."""
    document = Document(file_path)
    content = []
    source_segments = []

    paragraph_number = 0
    table_number = 0

    for block in iter_document_blocks(document):
        if isinstance(block, Paragraph):
            paragraph_number += 1
            paragraph_text = block.text.strip()

            if paragraph_text:
                content.append(paragraph_text)
                source_segments.append({
                    "source_type": "docx_paragraph",
                    "paragraph_number": paragraph_number,
                    "text": paragraph_text,
                })

        elif isinstance(block, Table):
            table_number += 1

            for row_number, row in enumerate(block.rows, start=1):
                cells = [
                    cell.text.strip().replace("\n", " ")
                    for cell in row.cells
                ]

                row_text = " | ".join(
                    cell for cell in cells if cell
                )

                if row_text:
                    content.append(row_text)
                    source_segments.append({
                        "source_type": "docx_table_row",
                        "table_number": table_number,
                        "row_number": row_number,
                        "cells": cells,
                        "text": row_text,
                    })

    return "\n".join(content), source_segments


def extract_pdf_text(file_path: str) -> str:
    """Extract embedded text from a digital PDF."""
    text, _ = extract_pdf_content(file_path)
    return text


def extract_docx_text(file_path: str) -> str:
    """Extract paragraphs and table contents from a DOCX document."""
    text, _ = extract_docx_content(file_path)
    return text


def extract_text(file_path: str) -> dict:
    """Extract text and structured source locations from PDF or DOCX."""
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    extension = path.suffix.lower()

    if extension not in SUPPORTED_EXTENSIONS:
        raise ValueError(
            f"Unsupported file type: {extension}. "
            "Only PDF and DOCX are supported."
        )

    if extension == ".pdf":
        text, source_segments = extract_pdf_content(str(path))
    else:
        text, source_segments = extract_docx_content(str(path))

    return {
        "file_name": path.name,
        "file_type": extension,
        "text": text,
        "character_count": len(text),
        "is_empty": not bool(text.strip()),
        "source_segments": source_segments,
    }
