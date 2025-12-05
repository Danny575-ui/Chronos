import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import streamlit as st
from chronos.embeddings.sentence_transformer_embedder import SentenceTransformerEmbedder
from chronos.vectorstore.faiss_hnsw import FaissHNSW
from chronos.rag.retriever import Retriever
from chronos.rag.reasoner import Reasoner
from chronos.rag.investigation_engine import InvestigationEngine
from chronos.config import FAISS_INDEX_PATH, EMBEDDING_DIM, DATA_DIR, INDEX_DIR
from chronos.ingestion.chunker import simple_chunk
from chronos.ingestion.pdf_parser import extract_text_from_pdf
from chronos.graph.entity_extractor import extract_entities
from chronos.graph.graph_builder import GraphBuilder
import json
from networkx.readwrite import json_graph
import networkx as nx

st.set_page_config(page_title="Chronos Investigation", layout="wide", initial_sidebar_state="expanded")

# Modern professional CSS
# Replace ONLY the st.markdown CSS section (around line 16-58)

st.markdown("""
<style>
    /* Minimal styling - keep Streamlit defaults */
    
    /* Just ensure text is visible */
    .stChatMessage p {
        color: inherit;
    }
    
    /* Suspect cards with subtle styling */
    .suspect-card {
        padding: 15px;
        margin: 10px 0;
        border-radius: 8px;
        border-left: 4px solid;
    }
    
    .suspect-card.critical {
        border-left-color: #d32f2f;
        background-color: rgba(211, 47, 47, 0.05);
    }
    
    .suspect-card.high {
        border-left-color: #f57c00;
        background-color: rgba(245, 124, 0, 0.05);
    }
    
    .suspect-card.medium {
        border-left-color: #fbc02d;
        background-color: rgba(251, 192, 45, 0.05);
    }
    
    /* Layer badges */
    .layer-badge {
        display: inline-block;
        padding: 4px 10px;
        border-radius: 12px;
        font-size: 11px;
        font-weight: bold;
        margin-right: 6px;
        color: white;
    }
    
    .layer-1 { background-color: #2196f3; }
    .layer-2 { background-color: #9c27b0; }
    .layer-3 { background-color: #ff9800; }
    .layer-4 { background-color: #f44336; }
</style>
""", unsafe_allow_html=True)

def load_vectorstore():
    try:
        store = FaissHNSW.load(dim=EMBEDDING_DIM, index_path=str(FAISS_INDEX_PATH))
        return store
    except:
        return None

def load_graph():
    try:
        with open(DATA_DIR / "graph.json", 'r') as f:
            g_json = json.load(f)
        return json_graph.node_link_graph(g_json)
    except:
        return nx.MultiDiGraph()

def process_uploaded_file(uploaded_file, store, embedder, graph_builder):
    """Process uploaded file and add to index"""
    try:
        file_path = DATA_DIR / uploaded_file.name
        with open(file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        
        if uploaded_file.name.endswith('.pdf'):
            text = extract_text_from_pdf(str(file_path))
        else:
            text = file_path.read_text(encoding='utf-8')
        
        chunks = simple_chunk(text)
        vectors = embedder.embed(chunks)
        metadatas = [
            {"doc_id": uploaded_file.name, "chunk_id": f"{uploaded_file.name}::chunk{i}", 
             "text": c, "source": uploaded_file.name}
            for i, c in enumerate(chunks)
        ]
        ids = [f"{uploaded_file.name}::chunk{i}" for i in range(len(chunks))]
        
        store.add(vectors, metadatas, ids)
        store.save()
        
        entities = extract_entities(text)
        docs = [{"doc_id": uploaded_file.name, "text": text, "entities": entities, 
                 "metadata": {"source": uploaded_file.name}}]
        graph_builder.build_from_documents(docs)
        
        G = graph_builder.to_networkx()
        g_json = json_graph.node_link_data(G)
        with open(DATA_DIR / "graph.json", 'w') as f:
            json.dump(g_json, f)
        
        return True, len(chunks), len(entities)
    except Exception as e:
        st.error(f"Error processing file: {e}")
        return False, 0, 0

# Sidebar
st.sidebar.title("⚙️ Investigation Settings")

# Model selection (ONLY Llama 3.1 and 3.2)
st.sidebar.subheader("🤖 AI Model")
model = st.sidebar.radio(
    "Llama Version",
    ["llama3.2", "llama3.1"],
    index=0,
    help="Select Llama model (3.2 recommended - 3GB)"
)

# Ollama status
import requests
try:
    response = requests.get("http://localhost:11434/api/tags", timeout=2)
    if response.status_code == 200:
        st.sidebar.success("✅ Ollama Connected")
    else:
        st.sidebar.error("❌ Ollama Error")
except:
    st.sidebar.error("❌ Ollama Not Running")
    st.sidebar.code("ollama serve", language="bash")

st.sidebar.markdown("---")

# File Upload
st.sidebar.subheader("📁 Upload Case Files")
uploaded_files = st.sidebar.file_uploader(
    "Add evidence (PDF/TXT)",
    type=['pdf', 'txt'],
    accept_multiple_files=True
)

if uploaded_files and st.sidebar.button("📤 Process Files", type="primary", use_container_width=True):
    embedder = SentenceTransformerEmbedder()
    store = load_vectorstore()
    
    if store is None:
        store = FaissHNSW(dim=EMBEDDING_DIM, index_path=str(FAISS_INDEX_PATH))
    
    graph_builder = GraphBuilder()
    try:
        G = load_graph()
        graph_builder.G = G
    except:
        pass
    
    progress = st.sidebar.progress(0)
    status = st.sidebar.empty()
    
    for i, file in enumerate(uploaded_files):
        status.text(f"Processing {file.name}...")
        success, chunks, entities = process_uploaded_file(file, store, embedder, graph_builder)
        if success:
            st.sidebar.success(f"✅ {file.name}: {chunks} chunks, {entities} entities")
        progress.progress((i + 1) / len(uploaded_files))
    
    status.text("✅ All files processed!")
    st.rerun()

# Main UI
st.title("🔍 Chronos Investigation System")
st.caption("Professional 4-Layer Criminal Investigation AI")

# Load components
embedder = SentenceTransformerEmbedder()
store = load_vectorstore()

if store is None:
    st.warning("⚠️ No case database found")
    st.info("👈 Upload case files using the sidebar to begin investigation")
    st.stop()

G = load_graph()
retriever = Retriever(store, embedder)

try:
    reasoner = Reasoner(llm_type="ollama", model_name=model)
    investigation_engine = InvestigationEngine(G, retriever, reasoner)
except Exception as e:
    st.error(f"❌ Failed to initialize AI: {e}")
    st.stop()

# Investigation Mode Selection
st.subheader("🎯 Investigation Mode")
mode = st.radio(
    "Select Mode",
    ["Quick Query", "Full 4-Layer Investigation"],
    horizontal=True
)

# Initialize session state
if 'messages' not in st.session_state:
    st.session_state.messages = []

# Chat interface
st.markdown("---")
st.subheader("💬 Investigation Chat")

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        
        if message["role"] == "assistant":
            # Show investigation layers if available
            if "investigation" in message:
                inv = message["investigation"]
                
                with st.expander("📊 4-Layer Analysis", expanded=True):
                    # Create tabs for each layer
                    tab1, tab2, tab3, tab4 = st.tabs([
                        "🔵 Layer 1: Proximity", 
                        "🟣 Layer 2: Motives", 
                        "🟠 Layer 3: Contradictions", 
                        "🔴 Layer 4: Patterns"
                    ])
                    
                    with tab1:
                        for suspect in inv["layer1_proximity"][:5]:
                            risk = suspect['risk_level'].lower()
                            st.markdown(f"""
                            <div class="suspect-card {risk}">
                                <span class="layer-badge layer-1">LAYER 1</span>
                                <strong>{suspect['name']}</strong> - Risk: {suspect['risk_level']} (Score: {suspect['score']})<br>
                                <small>Evidence: {', '.join(suspect['evidence'][:2])}</small>
                            </div>
                            """, unsafe_allow_html=True)
                    
                    with tab2:
                        for suspect in inv["layer2_motives"][:5]:
                            risk = suspect['risk_level'].lower()
                            st.markdown(f"""
                            <div class="suspect-card {risk}">
                                <span class="layer-badge layer-2">LAYER 2</span>
                                <strong>{suspect['name']}</strong> - Risk: {suspect['risk_level']} (Score: {suspect['total_score']})<br>
                                <small>Motives: {', '.join(suspect.get('motives', [])[:2]) if suspect.get('motives') else 'None identified'}</small>
                            </div>
                            """, unsafe_allow_html=True)
                    
                    with tab3:
                        for suspect in inv["layer3_contradictions"][:5]:
                            risk = suspect['risk_level'].lower()
                            st.markdown(f"""
                            <div class="suspect-card {risk}">
                                <span class="layer-badge layer-3">LAYER 3</span>
                                <strong>{suspect['name']}</strong> - Risk: {suspect['risk_level']} (Score: {suspect['total_score']})<br>
                                <small>Red Flags: {', '.join(suspect.get('contradictions', [])[:2]) if suspect.get('contradictions') else 'None detected'}</small>
                            </div>
                            """, unsafe_allow_html=True)
                    
                    with tab4:
                        for suspect in inv["layer4_patterns"][:5]:
                            risk = suspect['risk_level'].lower()
                            st.markdown(f"""
                            <div class="suspect-card {risk}">
                                <span class="layer-badge layer-4">LAYER 4</span>
                                <strong>{suspect['name']}</strong> - Risk: {suspect['risk_level']} (Score: {suspect['total_score']})<br>
                                <small>Patterns: {', '.join(suspect.get('patterns', [])[:2]) if suspect.get('patterns') else 'No patterns found'}</small>
                            </div>
                            """, unsafe_allow_html=True)
            
            # Show sources
            elif "sources" in message:
                with st.expander("📄 Evidence Sources"):
                    for i, src in enumerate(message["sources"], 1):
                        st.caption(f"**Source {i}:** {src['source']}")
                        st.text(src['text'][:300] + "...")

# Chat input
if prompt := st.chat_input("Ask about the investigation..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    
    with st.chat_message("assistant"):
        if mode == "Full 4-Layer Investigation":
            with st.spinner("🔍 Running 4-layer investigation analysis..."):
                result = investigation_engine.investigate(prompt)
                response = result["final_report"]
                
                st.markdown(response)
                
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": response,
                    "investigation": result
                })
        else:
            with st.spinner("Searching evidence..."):
                hits = retriever.retrieve(prompt, k=5)
                
                if not hits:
                    response = "No relevant information found."
                    st.markdown(response)
                    st.session_state.messages.append({"role": "assistant", "content": response})
                else:
                    context = [(d[0], d[1]) for d in hits]
                    result = reasoner.generate(prompt, context)
                    response = result.get('answer', 'No response.')
                    
                    st.markdown(response)
                    
                    sources = [{"source": d[1].get('source'), "text": d[1].get('text')} for d in hits[:3]]
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": response,
                        "sources": sources
                    })

# Clear button
if st.session_state.messages:
    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()