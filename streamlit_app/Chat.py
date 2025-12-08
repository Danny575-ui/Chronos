import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import streamlit as st
from chronos.embeddings.sentence_transformer_embedder import SentenceTransformerEmbedder
from chronos.vectorstore.faiss_hnsw import FaissHNSW
from chronos.rag.retriever import Retriever
from chronos.rag.reasoner import Reasoner
from chronos.rag.crime_analyzer import CrimeAnalyzer
from chronos.config import FAISS_INDEX_PATH, EMBEDDING_DIM, DATA_DIR
from chronos.ingestion.chunker import simple_chunk
from chronos.ingestion.pdf_parser import extract_text_from_pdf
from chronos.graph.entity_extractor import extract_entities
from chronos.graph.graph_builder import GraphBuilder
import json
from networkx.readwrite import json_graph
import networkx as nx

st.set_page_config(page_title="Chronos Investigation", layout="wide", initial_sidebar_state="expanded")

# Dark Mode CSS
st.markdown("""
<style>
    /* Dark theme */
    .stApp {
        background-color: #0e1117;
        color: #fafafa;
    }
    
    /* Sidebar dark */
    [data-testid="stSidebar"] {
        background-color: #1a1d24;
    }
    
    /* Chat messages */
    .stChatMessage {
        background-color: #1e2228 !important;
        border-radius: 10px;
        padding: 15px;
        margin: 10px 0;
        border: 1px solid #2d3139;
    }
    
    .stChatMessage[data-testid="user-message"] {
        background-color: #1a2332 !important;
        border-left: 3px solid #4a9eff;
    }
    
    .stChatMessage[data-testid="assistant-message"] {
        background-color: #1e2228 !important;
        border-left: 3px solid #00d4aa;
    }
    
    /* Text colors */
    .stMarkdown, .stText, p, span {
        color: #e6e6e6 !important;
    }
    
    h1, h2, h3 {
        color: #ffffff !important;
    }
    
    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 10px 20px;
    }
    
    .stButton > button:hover {
        background: linear-gradient(135deg, #764ba2 0%, #667eea 100%);
        box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
    }
    
    /* Detail button */
    .detail-button {
        background-color: #2d3748;
        color: #4a9eff;
        border: 1px solid #4a9eff;
        padding: 8px 16px;
        border-radius: 6px;
        cursor: pointer;
        margin: 10px 0;
        display: inline-block;
    }
    
    .detail-button:hover {
        background-color: #4a9eff;
        color: white;
    }
    
    /* Input box */
    .stTextInput input {
        background-color: #1e2228;
        color: #fafafa;
        border: 1px solid #2d3139;
    }
    
    /* Expanders */
    .streamlit-expanderHeader {
        background-color: #1e2228;
        color: #4a9eff !important;
        border-radius: 6px;
    }
    
    /* Success/Error messages */
    .stSuccess {
        background-color: #1a3a2a;
        color: #00ff88;
    }
    
    .stError {
        background-color: #3a1a1a;
        color: #ff6b6b;
    }
    
    .stWarning {
        background-color: #3a2f1a;
        color: #ffd700;
    }
    
    /* Recommendation boxes */
    .recommendation-box {
        background-color: #1a2332;
        border-left: 4px solid #ffd700;
        padding: 12px;
        margin: 10px 0;
        border-radius: 6px;
        color: #e6e6e6;
    }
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
        return False, 0, 0

def generate_short_summary(full_response: str) -> str:
    """Extract 2-3 line summary from full response"""
    # Take first paragraph or first 2-3 sentences
    lines = full_response.split('\n')
    summary_lines = []
    
    for line in lines:
        if line.strip() and not line.strip().startswith('#') and not line.strip().startswith('*'):
            summary_lines.append(line.strip())
            if len(summary_lines) >= 2:
                break
    
    if summary_lines:
        return ' '.join(summary_lines[:2])
    else:
        # Fallback: take first 300 characters
        return full_response[:300] + "..."

# Sidebar
st.sidebar.title("⚙️ Investigation Settings")

# Model selection - ONLY chronos-investigator and llama3.2
st.sidebar.subheader("🤖 AI Model")
model = st.sidebar.radio(
    "Select Model",
    ["chronos-investigator", "llama3.2"],
    index=1,  # Default to llama3.2 (it works)
    help="Choose investigation AI model"
)

if model == "chronos-investigator":
    st.sidebar.info("ℹ️ Using custom investigation model")
else:
    st.sidebar.success("✅ Using Llama 3.2")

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
st.caption("Professional Crime Analysis AI")

# Load components
embedder = SentenceTransformerEmbedder()
store = load_vectorstore()

if store is None:
    st.warning("⚠️ No case database found")
    st.info("👈 Upload case files using the sidebar to begin investigation")
    st.stop()

retriever = Retriever(store, embedder)

try:
    reasoner = Reasoner(llm_type="ollama", model_name=model)
    crime_analyzer = CrimeAnalyzer(retriever, reasoner)
except Exception as e:
    st.error(f"❌ Failed to initialize AI: {e}")
    st.stop()

# Initialize session state
if 'messages' not in st.session_state:
    st.session_state.messages = []

if 'pending_detail_index' not in st.session_state:
    st.session_state.pending_detail_index = None

# Chat interface
st.subheader("💬 Investigation Chat")

# Display chat history
for idx, message in enumerate(st.session_state.messages):
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        
        # Show "Get Details" button if this is a summary
        if message["role"] == "assistant" and message.get("has_details"):
            if message.get("show_details"):
                # Show full details
                with st.expander("📋 Full Investigation Details", expanded=True):
                    st.markdown(message["full_response"])
            else:
                # Show button to get details
                if st.button(f"🔍 Get Full Details", key=f"detail_{idx}"):
                    st.session_state.messages[idx]["show_details"] = True
                    st.rerun()
        
        # Show recommendations if available
        if message["role"] == "assistant" and message.get("recommendations"):
            st.markdown(f"""
            <div class="recommendation-box">
            <strong>💡 Investigative Recommendations:</strong><br>
            {message["recommendations"]}
            </div>
            """, unsafe_allow_html=True)

# Chat input
if prompt := st.chat_input("Ask about the investigation..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    
    with st.chat_message("assistant"):
        with st.spinner("🔍 Analyzing case..."):
            # Get full analysis
            full_response = crime_analyzer.analyze(prompt)
            
            # Extract recommendations (lines starting with bullet points or containing "recommend", "suggest")
            recommendations = []
            for line in full_response.split('\n'):
                if ('recommend' in line.lower() or 'suggest' in line.lower() or 
                    'consider' in line.lower() or line.strip().startswith('•') or
                    line.strip().startswith('-')):
                    recommendations.append(line.strip())
            
            recommendations_text = '<br>'.join(recommendations[:5]) if recommendations else None
            
            # Generate short summary (2-3 lines)
            short_summary = generate_short_summary(full_response)
            
            # Display short summary
            st.markdown(short_summary)
            
            # Show recommendations inline
            if recommendations_text:
                st.markdown(f"""
                <div class="recommendation-box">
                <strong>💡 Recommendations:</strong><br>
                {recommendations_text}
                </div>
                """, unsafe_allow_html=True)
            
            # Store in session with details
            st.session_state.messages.append({
                "role": "assistant",
                "content": short_summary,
                "full_response": full_response,
                "recommendations": recommendations_text,
                "has_details": True,
                "show_details": False
            })
            
            # Show immediate "Get Details" button
            if st.button("🔍 Get Full Details", key="detail_new"):
                st.session_state.messages[-1]["show_details"] = True
                st.rerun()

# Clear button
if st.session_state.messages:
    col1, col2 = st.columns([4, 1])
    with col2:
        if st.button("🗑️ Clear Chat", use_container_width=True):
            st.session_state.messages = []
            st.session_state.pending_detail_index = None
            st.rerun()

# Quick examples
with st.expander("💡 Example Questions"):
    st.markdown("""
    **Suspect Analysis:**
    - "Who is the suspect?"
    - "Who could have committed this crime?"
    
    **Victimology:**
    - "Why was the victim targeted?"
    - "Analyze the victim's background"
    
    **Evidence:**
    - "What evidence do we have?"
    - "What's the strongest evidence?"
    
    **Case Linkage:**
    - "Are these cases linked?"
    - "Find similar patterns across cases"
    
    **Investigation Help:**
    - "I'm stuck, what should I do next?"
    - "Suggest next investigative steps"
    - "What evidence gaps exist?"
    """)