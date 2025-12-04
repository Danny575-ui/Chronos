import faiss, numpy as np, pickle
from pathlib import Path
from typing import List, Tuple

class FaissHNSW:
    def __init__(self, dim: int, index_path: str = None, ef_construction: int = 200, M: int = 32):
        self.dim = dim
        self.index_path = Path(index_path) if index_path else None
        self.index = faiss.IndexHNSWFlat(dim, M)
        self.index.hnsw.efConstruction = ef_construction
        self.metadata = []
        self.ids = []
    def add(self, vectors: List[np.ndarray], metadatas: List[dict], ids: List[str]=None):
        arr = np.vstack(vectors).astype('float32')
        self.index.add(arr)
        self.metadata.extend(metadatas)
        if ids:
            self.ids.extend(ids)
        else:
            base = len(self.ids)
            self.ids.extend([str(base+i) for i in range(arr.shape[0])])
    def search(self, query_vector: np.ndarray, k: int =5) -> List[Tuple[float, dict]]:
        q = np.array([query_vector]).astype('float32')
        D,I = self.index.search(q,k)
        results=[]
        for d, idx in zip(D[0], I[0]):
            if idx<0 or idx>=len(self.metadata): continue
            results.append((float(d), self.metadata[idx]))
        return results
    def save(self, index_path: str=None, metadata_path: str=None):
        if index_path is None and self.index_path: index_path = str(self.index_path)
        if index_path: faiss.write_index(self.index, index_path)
        if metadata_path is None and self.index_path: metadata_path = str(self.index_path.with_suffix('.pkl'))
        if metadata_path:
            with open(metadata_path,'wb') as f: pickle.dump({'metadata': self.metadata, 'ids': self.ids}, f)
    @classmethod
    def load(cls, dim:int, index_path:str, metadata_path:str=None):
        inst = cls(dim, index_path=index_path)
        inst.index = faiss.read_index(index_path)
        if metadata_path is None: metadata_path = str(Path(index_path).with_suffix('.pkl'))
        try:
            with open(metadata_path,'rb') as f:
                data = pickle.load(f)
                inst.metadata = data.get('metadata', [])
                inst.ids = data.get('ids', [])
        except Exception:
            inst.metadata = []
            inst.ids = []
        return inst
