from pathlib import Path
from .pdf_parser import extract_text_from_pdf
from .ocr_parser import smart_extract_from_pdf, extract_text_from_image


def load_documents_from_folder(folder: str):
    """
    Yield tuples (doc_id, text, metadata)
    Now supports: PDF (text & scanned), TXT, images (JPG, PNG, TIFF)
    """
    folder = Path(folder)
    
    # Process PDFs (with smart OCR fallback)
    for p in folder.rglob("*.pdf"):
        print(f"Loading PDF: {p.name}")
        text = smart_extract_from_pdf(str(p))
        doc_id = p.stem
        metadata = {"path": str(p), "source": "pdf", "format": "pdf"}
        yield doc_id, text, metadata
    
    # Process text files
    for p in folder.rglob("*.txt"):
        print(f"Loading TXT: {p.name}")
        text = p.read_text(encoding="utf-8", errors='ignore')
        doc_id = p.stem
        metadata = {"path": str(p), "source": "txt", "format": "text"}
        yield doc_id, text, metadata
    
    # Process images (OCR)
    image_extensions = ['*.jpg', '*.jpeg', '*.png', '*.tiff', '*.bmp']
    for ext in image_extensions:
        for p in folder.rglob(ext):
            print(f"Loading Image (OCR): {p.name}")
            text = extract_text_from_image(str(p))
            doc_id = p.stem
            metadata = {"path": str(p), "source": p.suffix[1:], "format": "image"}
            yield doc_id, text, metadata