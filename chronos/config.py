from pathlib import Path
import os

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
INDEX_DIR = BASE_DIR / "indexes"

os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(INDEX_DIR, exist_ok=True)

EMBEDDING_MODEL = "all-MiniLM-L6-v2"
EMBEDDING_DIM = 384

FAISS_INDEX_PATH = INDEX_DIR / "faiss_hnsw.index"
FAISS_METADATA_PATH = INDEX_DIR / "faiss_metadata.pkl"

OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY")

STREAMLIT_PORT = int(os.environ.get("STREAMLIT_PORT", 8501))
