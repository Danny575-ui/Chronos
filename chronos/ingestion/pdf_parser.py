from pathlib import Path
try:
    import tika
    from tika import parser
    tika.initVM()
    TIKA_AVAILABLE = True
except Exception:
    TIKA_AVAILABLE = False

def extract_text_from_pdf(path: str) -> str:
    p = Path(path)
    if not p.exists():
        return ""
    if TIKA_AVAILABLE:
        parsed = parser.from_file(str(p))
        return parsed.get('content','') or ''
    else:
        try:
            import PyPDF2
            text = []
            with open(p, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                for page in reader.pages:
                    text.append(page.extract_text() or '')
            return '\n\n'.join(text)
        except Exception:
            return p.read_text(encoding='utf-8', errors='ignore')
