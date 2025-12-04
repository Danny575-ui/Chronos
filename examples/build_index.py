"""Build index and graph from PDFs in a folder."""
import sys, json
from chronos.ingestion.loader import load_documents_from_folder
from chronos.ingestion.chunker import simple_chunk
from chronos.embeddings.sentence_transformer_embedder import SentenceTransformerEmbedder
from chronos.vectorstore.faiss_hnsw import FaissHNSW
from chronos.graph.entity_extractor import extract_entities
from chronos.graph.graph_builder import GraphBuilder
from chronos.config import FAISS_INDEX_PATH, EMBEDDING_DIM, DATA_DIR

def build_index(folder):
    docs = []; texts=[]; metadatas=[]; ids=[]
    embedder = SentenceTransformerEmbedder()
    for doc_id, text, metadata in load_documents_from_folder(folder):
        chunks = simple_chunk(text)
        for i,c in enumerate(chunks):
            cid = f"{doc_id}::chunk{i}"
            texts.append(c)
            metadatas.append({"doc_id": doc_id, "chunk_id": cid, "text": c, "source": metadata.get('path')})
            ids.append(cid)
        ents = extract_entities(text)
        docs.append({"doc_id": doc_id, "text": text, "entities": ents, "metadata": metadata})
    print('Embedding... (this may take a while)')
    vectors = embedder.embed(texts)
    print('Building FAISS...')
    store = FaissHNSW(dim=EMBEDDING_DIM, index_path=str(FAISS_INDEX_PATH))
    store.add(vectors, metadatas, ids)
    store.save()
    print('Building graph...')
    gb = GraphBuilder(); gb.build_from_documents(docs); G = gb.to_networkx()
    from networkx.readwrite import json_graph
    g_json = json_graph.node_link_data(G)
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with open(DATA_DIR / 'graph.json','w') as f: json.dump(g_json, f)
    print('Done.')
if __name__=='__main__':
    folder = sys.argv[1] if len(sys.argv)>1 else './case_pdfs'
    build_index(folder)
