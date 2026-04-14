import re
from pathlib import Path

import fitz
from docx import Document


SUPPORTED_EXTENSIONS = {".txt", ".pdf", ".docx"}


class UnsupportedFileType(ValueError):
    pass


def extract_text(file_path: Path) -> str:
    suffix = file_path.suffix.lower()

    if suffix not in SUPPORTED_EXTENSIONS:
        supported = ", ".join(sorted(SUPPORTED_EXTENSIONS))
        raise UnsupportedFileType(f"Unsupported file type. Supported files: {supported}")

    if suffix == ".txt":
        return file_path.read_text(encoding="utf-8", errors="ignore")

    if suffix == ".pdf":
        return _extract_pdf_text(file_path)

    if suffix == ".docx":
        return _extract_docx_text(file_path)

    return ""


def clean_text(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def _extract_pdf_text(file_path: Path) -> str:
    text_parts: list[str] = []
    with fitz.open(file_path) as pdf:
        for page in pdf:
            text_parts.append(page.get_text())
    return "\n".join(text_parts)


def _extract_docx_text(file_path: Path) -> str:
    document = Document(file_path)
    paragraphs = [paragraph.text for paragraph in document.paragraphs]
    table_cells: list[str] = []

    for table in document.tables:
        for row in table.rows:
            for cell in row.cells:
                table_cells.append(cell.text)

    return "\n".join(paragraphs + table_cells)
