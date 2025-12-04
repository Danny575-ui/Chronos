from typing import List, Dict
class Retriever:
    def __init__(self, vector_store, embedder):
        self.vector_store = vector_store
        self.embedder = embedder
    def retrieve(self, query: str, k: int = 5) -> List[Dict]:
        qv = self.embedder.embed([query])[0]
        hits = self.vector_store.search(qv, k=k)
        return hits
