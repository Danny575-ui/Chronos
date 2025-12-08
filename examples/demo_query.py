import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from chronos.embeddings.sentence_transformer_embedder import SentenceTransformerEmbedder
from chronos.vectorstore.faiss_hnsw import FaissHNSW
from chronos.rag.retriever import Retriever
from chronos.rag.reasoner import Reasoner
from chronos.config import FAISS_INDEX_PATH, EMBEDDING_DIM

embedder = SentenceTransformerEmbedder()
store = FaissHNSW.load(dim=EMBEDDING_DIM, index_path=str(FAISS_INDEX_PATH))
retriever = Retriever(store, embedder)
reasoner = Reasoner()

q = 'Who is linked to the downtown robbery?'
hits = retriever.retrieve(q, k=5)
for s, md in hits:
    print(s, md.get('doc_id'))
print(reasoner.generate(q, hits).get('answer'))
