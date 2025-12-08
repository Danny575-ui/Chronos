"""
Enhanced index builder with OCR, spaCy NER, and semantic relationships
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from chronos.ingestion.loader import load_documents_from_folder
from chronos.ingestion.chunker import simple_chunk
from chronos.embeddings.sentence_transformer_embedder import SentenceTransformerEmbedder
from chronos.vectorstore.faiss_hnsw import FaissHNSW
from chronos.graph.spacy_entity_extractor import extract_entities_spacy, extract_relationships
from chronos.graph.semantic_graph_builder import SemanticGraphBuilder
from chronos.config import FAISS_INDEX_PATH, EMBEDDING_DIM, DATA_DIR
import json

def build_index(folder):
    """Build FAISS index and semantic knowledge graph"""
    
    print("=" * 60)
    print("CHRONOS ENHANCED INDEX BUILDER")
    print("Features: OCR, spaCy NER, Semantic Relationships")
    print("=" * 60)
    
    docs = []
    embedder = SentenceTransformerEmbedder()
    texts = []
    metadatas = []
    ids = []
    
    print("\n📄 Loading and processing documents...")
    
    for doc_id, text, metadata in load_documents_from_folder(folder):
        if not text or len(text.strip()) < 10:
            print(f"  ⚠️ Skipping {doc_id} - no text extracted")
            continue
        
        # Chunk text
        chunks = simple_chunk(text)
        print(f"  ✅ {doc_id}: {len(text)} chars → {len(chunks)} chunks")
        
        # Add chunks to vectors
        for i, c in enumerate(chunks):
            cid = f"{doc_id}::chunk{i}"
            texts.append(c)
            md = {
                "doc_id": doc_id,
                "chunk_id": cid,
                "text": c,
                "source": metadata.get('path'),
                "format": metadata.get('format', 'unknown')
            }
            metadatas.append(md)
            ids.append(cid)
        
        # Extract entities using spaCy
        print(f"  🧠 Extracting entities with spaCy NER...")
        entities = extract_entities_spacy(text)
        print(f"     Found {len(entities)} entities")
        
        # Extract relationships
        print(f"  🔗 Extracting relationships...")
        relationships = extract_relationships(text)
        print(f"     Found {len(relationships)} relationships")
        
        # Store for graph
        docs.append({
            "doc_id": doc_id,
            "text": text,
            "entities": entities,
            "relationships": relationships,
            "metadata": metadata
        })
    
    if not texts:
        print("\n❌ No documents processed! Add files to the folder.")
        return
    
    print(f"\n📊 Total: {len(texts)} chunks from {len(docs)} documents")
    
    # Build FAISS index
    print("\n🔢 Creating embeddings...")
    vectors = embedder.embed(texts)
    print(f"  ✅ Created {len(vectors)} embeddings (384 dimensions)")
    
    print("\n💾 Building FAISS HNSW index...")
    store = FaissHNSW(dim=EMBEDDING_DIM, index_path=str(FAISS_INDEX_PATH))
    store.add(vectors, metadatas, ids)
    store.save()
    print(f"  ✅ FAISS index saved to {FAISS_INDEX_PATH}")
    
    # Build semantic knowledge graph
    print("\n🕸️ Building semantic knowledge graph...")
    graph_builder = SemanticGraphBuilder(embedder=embedder)
    graph_builder.build_from_documents(docs)
    G = graph_builder.to_networkx()
    
    print(f"  ✅ Graph: {G.number_of_nodes()} nodes, {G.number_of_edges()} edges")
    
    # Count entity types
    entity_types = {}
    for node in G.nodes():
        node_type = G.nodes[node].get('type', 'unknown')
        entity_types[node_type] = entity_types.get(node_type, 0) + 1
    
    print("\n  📊 Entity breakdown:")
    for ent_type, count in sorted(entity_types.items(), key=lambda x: x[1], reverse=True):
        print(f"     {ent_type}: {count}")
    
    # Count relationship types
    rel_types = {}
    for u, v, data in G.edges(data=True):
        rel_type = data.get('type', 'unknown')
        rel_types[rel_type] = rel_types.get(rel_type, 0) + 1
    
    print("\n  🔗 Relationship breakdown:")
    for rel_type, count in sorted(rel_types.items(), key=lambda x: x[1], reverse=True)[:10]:
        print(f"     {rel_type}: {count}")
    
    # Save graph
    from networkx.readwrite import json_graph
    g_json = json_graph.node_link_data(G)
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with open(DATA_DIR / "graph.json", 'w') as f:
        json.dump(g_json, f)
    print(f"\n  ✅ Graph saved to {DATA_DIR / 'graph.json'}")
    
    print("\n" + "=" * 60)
    print("✅ INDEX BUILD COMPLETE!")
    print("=" * 60)
    print(f"\nNext step: Run Streamlit")
    print("  streamlit run streamlit_app\\Chat.py")


if __name__ == '__main__':
    folder = sys.argv[1] if len(sys.argv) > 1 else "./case_pdfs"
    build_index(folder)