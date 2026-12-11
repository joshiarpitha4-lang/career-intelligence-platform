"""Read resume text from .txt, .pdf or .docx files."""
import io


def read_resume(filename, data):
    ext = filename.lower().rsplit(".", 1)[-1]
    if ext == "txt":
        return data.decode("utf-8", errors="ignore")
    if ext == "pdf":
        try:
            from pypdf import PdfReader
        except ImportError:
            raise ImportError("To read PDF files run: python -m pip install pypdf")
        reader = PdfReader(io.BytesIO(data))
        return "\n".join((page.extract_text() or "") for page in reader.pages)
    if ext == "docx":
        try:
            import docx
        except ImportError:
            raise ImportError("To read Word files run: python -m pip install python-docx")
        d = docx.Document(io.BytesIO(data))
        parts = [p.text for p in d.paragraphs]
        for table in d.tables:
            for row in table.rows:
                parts.append(" | ".join(cell.text for cell in row.cells))
        return "\n".join(parts)
    raise ValueError(f"Unsupported file type: .{ext} (use .txt, .pdf or .docx)")
