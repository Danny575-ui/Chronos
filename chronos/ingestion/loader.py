from pathlib import Path
from .pdf_parser import extract_text_from_pdf

def load_documents_from_folder(folder: str):
    folder = Path(folder)
    for p in folder.rglob("*.pdf"):
        text = extract_text_from_pdf(str(p))
        doc_id = p.stem
        metadata = {"path": str(p), "source": "pdf"}
        yield doc_id, text, metadata
    for p in folder.rglob("*.txt"):
        text = p.read_text(encoding="utf-8", errors="ignore")
        doc_id = p.stem
        metadata = {"path": str(p), "source": "txt"}
        yield doc_id, text, metadata
