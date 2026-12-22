import io

MAX_BYTES = 5 * 1024 * 1024


class ResumeError(Exception):
    def __init__(self, status: int, detail: str):
        self.status, self.detail = status, detail


def parse_resume(filename: str, content: bytes) -> str:
    name = (filename or "").lower()
    if not content:
        raise ResumeError(400, "The uploaded file is empty.")
    if len(content) > MAX_BYTES:
        raise ResumeError(413, "Resume must be smaller than 5 MB.")

    if name.endswith(".pdf"):
        if not content.startswith(b"%PDF-"):
            raise ResumeError(400, "The selected file is not a valid PDF.")
        try:
            import pymupdf
            with pymupdf.open(stream=content, filetype="pdf") as doc:
                if doc.needs_pass:
                    raise ResumeError(400, "This PDF is password protected.")
                text = "\n".join(page.get_text("text") for page in doc)
        except ResumeError:
            raise
        except Exception:
            raise ResumeError(400, "Unable to read this PDF file.")
    elif name.endswith(".docx"):
        try:
            from docx import Document
            doc = Document(io.BytesIO(content))
            parts = [p.text for p in doc.paragraphs]
            for table in doc.tables:
                for row in table.rows:
                    parts.extend(cell.text for cell in row.cells)
            text = "\n".join(parts)
        except Exception:
            raise ResumeError(400, "Unable to read this Word document.")
    elif name.endswith(".txt"):
        text = content.decode("utf-8", errors="ignore")
    else:
        raise ResumeError(400, "Supported formats: PDF, DOCX or TXT.")

    if not text.strip():
        raise ResumeError(422, "No readable text found. If this is a scanned PDF, use an OCR-enabled PDF or paste the text.")
    return text
