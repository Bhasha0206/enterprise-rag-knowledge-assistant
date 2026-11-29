
from pathlib import Path
from pypdf import PdfReader
from docx import Document


def extract_pdf(file_path: str) -> list[dict]:
    reader = PdfReader(file_path)
    documents = []

    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""

        if text.strip():
            documents.append({
                "page": page_number,
                "text": text.strip()
            })

    return documents


def extract_txt(file_path: str) -> list[dict]:
    text = Path(file_path).read_text(encoding="utf-8")

    return [{
        "page": 1,
        "text": text.strip()
    }] if text.strip() else []


def extract_docx(file_path: str) -> list[dict]:
    document = Document(file_path)

    paragraphs = [
        paragraph.text.strip()
        for paragraph in document.paragraphs
        if paragraph.text.strip()
    ]

    text = "\n".join(paragraphs)

    return [{
        "page": 1,
        "text": text
    }] if text.strip() else []


def process_document(file_path: str) -> list[dict]:
    extension = Path(file_path).suffix.lower()

    if extension == ".pdf":
        return extract_pdf(file_path)

    if extension == ".txt":
        return extract_txt(file_path)

    if extension == ".docx":
        return extract_docx(file_path)

    raise ValueError(
        f"Unsupported document format: {extension}"
    )
