"""Document parser - extracts text from PDF and DOCX files."""
import io
import re
from PyPDF2 import PdfReader
from docx import Document


def parse_document(content: bytes, file_ext: str) -> dict:
    """Parse uploaded document and return text + paragraphs."""
    if file_ext == "pdf":
        text = _parse_pdf(content)
    elif file_ext == "docx":
        text = _parse_docx(content)
    else:
        raise ValueError(f"Unsupported file type: {file_ext}")

    paragraphs = _segment_paragraphs(text)
    return {"text": text, "paragraphs": paragraphs}


def _parse_pdf(content: bytes) -> str:
    reader = PdfReader(io.BytesIO(content))
    text_parts = []
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text_parts.append(page_text)
    return "\n".join(text_parts)


def _parse_docx(content: bytes) -> str:
    doc = Document(io.BytesIO(content))
    text_parts = []
    for para in doc.paragraphs:
        if para.text.strip():
            text_parts.append(para.text.strip())
    return "\n\n".join(text_parts)


def _segment_paragraphs(text: str) -> list:
    """Split text into meaningful paragraphs/clauses."""
    # Split on double newlines or numbered clause patterns
    raw_splits = re.split(r'\n\s*\n', text)

    paragraphs = []
    for i, chunk in enumerate(raw_splits):
        chunk = chunk.strip()
        if len(chunk) > 30:  # Skip very short fragments
            paragraphs.append({
                "id": i + 1,
                "text": chunk
            })

    return paragraphs
