from pathlib import Path
import io
def parse_file(filename: str, data: bytes) -> list[tuple[int,str]]:
    ext=Path(filename).suffix.lower()
    if ext in {".txt",".md",".markdown",".csv",".json"}:
        return [(1,data.decode("utf-8",errors="replace"))]
    if ext==".pdf":
        try:
            from pypdf import PdfReader
            reader=PdfReader(io.BytesIO(data))
            return [(i+1,page.extract_text() or "") for i,page in enumerate(reader.pages)]
        except ImportError as exc: raise ValueError("PDF support requires pypdf") from exc
    if ext==".docx":
        try:
            from docx import Document
            doc=Document(io.BytesIO(data))
            return [(1,"\n".join(p.text for p in doc.paragraphs))]
        except ImportError as exc: raise ValueError("DOCX support requires python-docx") from exc
    raise ValueError("Unsupported file type. Upload PDF, DOCX, TXT, or Markdown.")
