"""
Resume parser: extracts raw text from PDF and DOCX files.
"""

import io
import re


def parse_pdf(file_bytes: bytes) -> str:
    """Extract text from a PDF file given its raw bytes."""
    try:
        import pdfplumber
        text_parts = []
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(page_text)
        return "\n".join(text_parts)
    except Exception as e:
        raise RuntimeError(f"PDF parsing failed: {e}")


def parse_docx(file_bytes: bytes) -> str:
    """Extract text from a DOCX file given its raw bytes."""
    try:
        from docx import Document
        doc = Document(io.BytesIO(file_bytes))
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        # Also capture text from tables
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    if cell.text.strip():
                        paragraphs.append(cell.text.strip())
        return "\n".join(paragraphs)
    except Exception as e:
        raise RuntimeError(f"DOCX parsing failed: {e}")


def parse_resume(uploaded_file) -> str:
    """
    Parse a resume from a Streamlit UploadedFile object.
    Supports PDF, DOCX, and TXT formats. Returns cleaned plain text.

    Uses getvalue() instead of read() so the stream position does not advance.
    This makes the function safe to call multiple times on the same object
    across Streamlit reruns without exhausting the BytesIO buffer.
    """
    # getvalue() returns the full buffer contents regardless of stream position.
    # read() advances the pointer to EOF and returns b'' on subsequent calls —
    # that is the root cause of the "upload works once then clears" bug.
    if hasattr(uploaded_file, "getvalue"):
        file_bytes = uploaded_file.getvalue()
    else:
        file_bytes = uploaded_file.read()
    name = uploaded_file.name.lower()

    if name.endswith(".pdf"):
        raw_text = parse_pdf(file_bytes)
    elif name.endswith(".docx") or name.endswith(".doc"):
        raw_text = parse_docx(file_bytes)
    elif name.endswith(".txt"):
        raw_text = file_bytes.decode("utf-8", errors="ignore")
    else:
        raise ValueError(f"Unsupported file type: {uploaded_file.name}")

    return clean_text(raw_text)


def clean_text(text: str) -> str:
    """Normalize whitespace and remove control characters."""
    # Collapse multiple blank lines
    text = re.sub(r'\n{3,}', '\n\n', text)
    # Remove non-printable characters except common whitespace
    text = re.sub(r'[^\x20-\x7E\n\t]', ' ', text)
    # Collapse multiple spaces
    text = re.sub(r' {2,}', ' ', text)
    return text.strip()
