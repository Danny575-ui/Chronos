"""
OCR Parser using Tesseract
Extracts text from scanned PDFs and images
"""
import os
from pathlib import Path
from PIL import Image
import pytesseract

# Configure Tesseract path (Windows default)
if os.name == 'nt':  # Windows
    pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

try:
    from pdf2image import convert_from_path
    PDF2IMAGE_AVAILABLE = True
except ImportError:
    PDF2IMAGE_AVAILABLE = False


def extract_text_from_image(image_path: str) -> str:
    """
    Extract text from image using OCR
    Supports: JPG, PNG, TIFF, BMP
    """
    try:
        img = Image.open(image_path)
        text = pytesseract.image_to_string(img, lang='eng')
        return text.strip()
    except Exception as e:
        print(f"Error extracting text from image {image_path}: {e}")
        return ""


def extract_text_from_scanned_pdf(pdf_path: str) -> str:
    """
    Extract text from scanned PDF using OCR
    Converts PDF pages to images, then runs OCR
    """
    if not PDF2IMAGE_AVAILABLE:
        print("pdf2image not installed. Cannot process scanned PDFs.")
        return ""
    
    try:
        # Convert PDF to images
        images = convert_from_path(pdf_path, dpi=300)
        
        # OCR each page
        text_parts = []
        for i, img in enumerate(images):
            print(f"  OCR processing page {i+1}/{len(images)}...")
            page_text = pytesseract.image_to_string(img, lang='eng')
            text_parts.append(page_text)
        
        return "\n\n".join(text_parts).strip()
    except Exception as e:
        print(f"Error extracting text from scanned PDF {pdf_path}: {e}")
        return ""


def is_scanned_pdf(pdf_path: str) -> bool:
    """
    Detect if PDF is scanned (image-based) or text-based
    """
    try:
        import PyPDF2
        with open(pdf_path, 'rb') as f:
            reader = PyPDF2.PdfReader(f)
            # Check first page
            if len(reader.pages) > 0:
                text = reader.pages[0].extract_text() or ""
                # If very little text extracted, likely scanned
                return len(text.strip()) < 50
        return False
    except:
        return True  # Assume scanned if can't read


def smart_extract_from_pdf(pdf_path: str) -> str:
    """
    Smart PDF extraction: tries text extraction first, falls back to OCR
    """
    from .pdf_parser import extract_text_from_pdf
    
    # Try normal text extraction first
    text = extract_text_from_pdf(pdf_path)
    
    # If very little text, try OCR
    if len(text.strip()) < 100:
        print(f"  Detected scanned PDF, using OCR...")
        text = extract_text_from_scanned_pdf(pdf_path)
    
    return text