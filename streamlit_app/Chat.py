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

# Detective Analyst Professional Theme
st.markdown("""
<style>
    /* Main background - Cool slate gray */
    .stApp {
        background: linear-gradient(135deg, #2c3e50 0%, #34495e 100%);
    }
    
    /* Sidebar - Dark navy */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1e2936 0%, #2c3e50 100%);
        border-right: 2px solid #3498db;
    }
    
    [data-testid="stSidebar"] * {
        color: #ecf0f1 !important;
    }
    
    /* Chat messages - Steel cards with borders */
    .stChatMessage {
        background-color: #374151 !important;
        border-radius: 12px;
        padding: 20px;
        margin: 15px 0;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
        border: 1px solid #4b5563;
    }
    
    /* User message - Electric blue accent */
    .stChatMessage[data-testid="user-message"] {
        background: linear-gradient(135deg, #2563eb 0%, #1e40af 100%) !important;
        border-left: 5px solid #60a5fa;
    }
    
    /* Assistant message - Teal accent */
    .stChatMessage[data-testid="assistant-message"] {
        background: linear-gradient(135deg, #0891b2 0%, #0e7490 100%) !important;
        border-left: 5px solid #06b6d4;
    }
    
    /* All text - Crisp white/light gray */
    .stChatMessage p, .stChatMessage div, .stMarkdown, p, span, div, li {
        color: #f3f4f6 !important;
    }
    
    /* Headers - Bright amber */
    h1 {
        color: #fbbf24 !important;
        font-weight: 700;
        text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.5);
    }
    
    h2, h3, h4, h5, h6 {
        color: #60a5fa !important;
        font-weight: 600;
    }
    
    /* Buttons - Investigation blue */
    .stButton > button {
        background: linear-gradient(135deg, #3b82f6 0%, #1e40af 100%);
        color: white;
        border: 2px solid #60a5fa;
        border-radius: 8px;
        padding: 12px 28px;
        font-weight: 700;
        box-shadow: 0 0 20px rgba(59, 130, 246, 0.4);
        transition: all 0.3s ease;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    
    .stButton > button:hover {
        background: linear-gradient(135deg, #60a5fa 0%, #3b82f6 100%);
        box-shadow: 0 0 30px rgba(59, 130, 246, 0.6);
        transform: translateY(-2px);
        border-color: #93c5fd;
    }
    
    /* Input boxes - Dark with blue glow */
    .stTextInput input, .stTextArea textarea {
        background-color: #1f2937;
        color: #f3f4f6;
        border: 2px solid #374151;
        border-radius: 8px;
        padding: 12px;
    }
    
    .stTextInput input:focus, .stTextArea textarea:focus {
        border-color: #3b82f6;
        box-shadow: 0 0 15px rgba(59, 130, 246, 0.3);
        background-color: #111827;
    }
    
    /* Expanders - Evidence folder style */
    .streamlit-expanderHeader {
        background: linear-gradient(135deg, #374151 0%, #1f2937 100%);
        color: #fbbf24 !important;
        border-radius: 8px;
        border: 2px solid #4b5563;
        padding: 12px;
        font-weight: 600;
    }
    
    .streamlit-expanderHeader:hover {
        border-color: #3b82f6;
        box-shadow: 0 0 15px rgba(59, 130, 246, 0.2);
    }
    
    /* Success/Warning/Error - Investigation alerts */
    .stSuccess {
        background-color: #064e3b;
        color: #6ee7b7;
        border-left: 5px solid #10b981;
        border-radius: 8px;
        padding: 12px;
    }
    
    .stError {
        background-color: #7f1d1d;
        color: #fca5a5;
        border-left: 5px solid #ef4444;
        border-radius: 8px;
        padding: 12px;
    }
    
    .stWarning {
        background-color: #78350f;
        color: #fcd34d;
        border-left: 5px solid #f59e0b;
        border-radius: 8px;
        padding: 12px;
    }
    
    .stInfo {
        background-color: #1e3a8a;
        color: #93c5fd;
        border-left: 5px solid #3b82f6;
        border-radius: 8px;
        padding: 12px;
    }
    
    /* Recommendation box - Evidence tag style */
    .recommendation-box {
        background: linear-gradient(135deg, #7c2d12 0%, #92400e 100%);
        border: 2px solid #f59e0b;
        border-left: 5px solid #fbbf24;
        padding: 18px;
        margin: 15px 0;
        border-radius: 10px;
        color: #fef3c7;
        box-shadow: 0 0 20px rgba(245, 158, 11, 0.2);
    }
    
    .recommendation-box strong {
        color: #fbbf24;
        font-size: 1.1em;
    }
    
    .recommendation-box ul {
        margin-top: 10px;
        margin-bottom: 0;
    }
    
    .recommendation-box li {
        color: #fef3c7 !important;
        margin-bottom: 8px;
        line-height: 1.6;
    }
    
    /* Radio buttons - Investigation controls */
    .stRadio > div {
        background-color: #1f2937;
        padding: 12px;
        border-radius: 8px;
        border: 1px solid #374151;
    }
    
    /* File uploader - Case file intake */
    [data-testid="stFileUploader"] {
        background-color: #1f2937;
        border: 2px dashed #3b82f6;
        border-radius: 10px;
        padding: 25px;
    }
    
    /* Metrics - Investigation stats */
    [data-testid="stMetricValue"] {
        color: #fbbf24 !important;
        font-size: 2.5rem;
        font-weight: 700;
        text-shadow: 0 0 10px rgba(251, 191, 36, 0.5);
    }
    
    [data-testid="stMetricLabel"] {
        color: #9ca3af !important;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    
    /* Dataframe - Evidence table */
    .stDataFrame {
        background-color: #1f2937;
        border: 1px solid #374151;
        border-radius: 8px;
    }
    
    /* Spinner - Investigation in progress */
    .stSpinner > div {
        border-top-color: #3b82f6 !important;
    }
</style>
""", unsafe_allow_html=True)

def load_vectorstore():
    try:
        store = FaissHNSW.load(dim=EMBEDDING_DIM, index_path=str(FAISS_INDEX_PATH))
        return store
    except:
        return None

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

def extract_recommendations(full_response: str) -> list:
    """Extract recommendation bullets from response"""
    recommendations = []
    lines = full_response.split('\n')
    
    # Look for recommendation sections
    in_recommendation_section = False
    
    for line in lines:
        line_lower = line.lower().strip()
        
        # Check if entering recommendation section
        if any(keyword in line_lower for keyword in [
            'recommendation', 'suggest', 'consider', 'next step', 
            'action', 'priorit', 'investigate'
        ]):
            in_recommendation_section = True
            continue
        
        # Extract bullet points or numbered items
        if in_recommendation_section or any(keyword in line_lower for keyword in ['recommend', 'suggest', 'consider']):
            # Clean the line
            cleaned = line.strip()
            
            # Check if it's a bullet or numbered item
            if (cleaned.startswith('•') or cleaned.startswith('-') or 
                cleaned.startswith('*') or cleaned[0:2].replace('.', '').isdigit()):
                # Remove bullet/number prefix
                text = cleaned.lstrip('•-*0123456789. ')
                if len(text) > 10:  # Only if substantial
                    recommendations.append(text)
            # Also catch lines with "consider", "recommend" etc
            elif any(word in line_lower for word in ['consider:', 'recommend:', 'suggest:']):
                text = line.strip()
                if len(text) > 10:
                    recommendations.append(text)
    
    # If no recommendations found, look for automated recommendations section
    if not recommendations:
        if '📋 **AUTOMATED RECOMMENDATIONS:**' in full_response or 'AUTOMATED RECOMMENDATIONS' in full_response:
            parts = full_response.split('AUTOMATED RECOMMENDATIONS')
            if len(parts) > 1:
                auto_section = parts[1]
                for line in auto_section.split('\n'):
                    if '•' in line and len(line.strip()) > 10:
                        recommendations.append(line.strip())
    
    return recommendations[:7]  # Limit to top 7

def generate_short_summary(full_response: str) -> str:
    """Extract 2-3 line summary from full response"""
    lines = [l.strip() for l in full_response.split('\n') if l.strip()]
    
    # Skip headers and section markers
    summary_lines = []
    for line in lines:
        if (not line.startswith('#') and 
            not line.startswith('*') and 
            not line.upper() == line and  # Skip all-caps headers
            len(line) > 30 and  # Must be substantial
            not line.startswith('LAYER') and
            not line.startswith('PROTOCOL') and
            not 'ANALYSIS' in line.upper()[:30]):
            
            summary_lines.append(line)
            if len(summary_lines) >= 3:
                break
    
    if summary_lines:
        return ' '.join(summary_lines[:3])
    else:
        # Fallback: just take first 300 chars
        return full_response[:300].strip() + "..."

# Sidebar
st.sidebar.title("⚙️ INVESTIGATION CONTROL")

# Model selection
st.sidebar.subheader("🤖 AI MODEL")
model = st.sidebar.radio(
    "Select Model",
    ["llama3.2", "chronos-investigator"],
    index=0,
    help="Choose investigation AI model"
)

# Ollama status
import requests
try:
    response = requests.get("http://localhost:11434/api/tags", timeout=2)
    if response.status_code == 200:
        st.sidebar.success("✅ AI ONLINE")
    else:
        st.sidebar.error("❌ AI ERROR")
except:
    st.sidebar.error("❌ AI OFFLINE")

st.sidebar.markdown("---")

# File Upload
st.sidebar.subheader("📁 CASE FILE INTAKE")
uploaded_files = st.sidebar.file_uploader(
    "Upload Evidence (PDF/TXT)",
    type=['pdf', 'txt'],
    accept_multiple_files=True
)

if uploaded_files and st.sidebar.button("📤 PROCESS FILES", type="primary", use_container_width=True):
    embedder = SentenceTransformerEmbedder()
    store = load_vectorstore()
    
    if store is None:
        store = FaissHNSW(dim=EMBEDDING_DIM, index_path=str(FAISS_INDEX_PATH))
    
    graph_builder = GraphBuilder()
    try:
        with open(DATA_DIR / "graph.json", 'r') as f:
            g_json = json.load(f)
        G = json_graph.node_link_graph(g_json)
        graph_builder.G = G
    except:
        pass
    
    progress = st.sidebar.progress(0)
    status = st.sidebar.empty()
    
    for i, file in enumerate(uploaded_files):
        status.text(f"PROCESSING: {file.name}")
        success, chunks, entities = process_uploaded_file(file, store, embedder, graph_builder)
        if success:
            st.sidebar.success(f"✅ {file.name}: {chunks} chunks, {entities} entities")
        progress.progress((i + 1) / len(uploaded_files))
    
    status.text("✅ ALL FILES PROCESSED")
    st.rerun()

# Main UI
st.title("🔍 CHRONOS INVESTIGATION SYSTEM")
st.caption("Professional Crime Analysis & Intelligence Platform")

# Load components
embedder = SentenceTransformerEmbedder()
store = load_vectorstore()

if store is None:
    st.warning("⚠️ NO CASE DATABASE FOUND")
    st.info("👈 Upload case files using sidebar to initialize investigation")
    st.stop()

retriever = Retriever(store, embedder)

try:
    reasoner = Reasoner(llm_type="ollama", model_name=model)
    crime_analyzer = CrimeAnalyzer(retriever, reasoner)
except Exception as e:
    st.error(f"❌ FAILED TO INITIALIZE AI: {e}")
    st.stop()

# Initialize session state
if 'messages' not in st.session_state:
    st.session_state.messages = []
if 'show_details' not in st.session_state:
    st.session_state.show_details = {}

# Chat interface
st.subheader("💬 INVESTIGATION ANALYSIS")

# Display chat history
for idx, message in enumerate(st.session_state.messages):
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        
        # Show recommendations if available
        if message["role"] == "assistant" and message.get("recommendations"):
            recs = message["recommendations"]
            if recs:
                recs_html = "<br>".join([f"• {r}" for r in recs])
                st.markdown(f"""
                <div class="recommendation-box">
                <strong>💡 INVESTIGATIVE ACTIONS:</strong><br><br>
                {recs_html}
                </div>
                """, unsafe_allow_html=True)
        
        # Show "Get Details" button or full details
        if message["role"] == "assistant" and message.get("has_details"):
            # Check if details should be shown
            if st.session_state.show_details.get(idx, False):
                # Show full details
                with st.expander("📋 FULL INVESTIGATION REPORT", expanded=True):
                    st.markdown(message["full_response"])
            else:
                # Show button to get details
                if st.button(f"🔍 VIEW FULL ANALYSIS", key=f"detail_{idx}"):
                    st.session_state.show_details[idx] = True
                    st.rerun()

# Chat input
if prompt := st.chat_input("Enter investigation query..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    
    with st.chat_message("assistant"):
        with st.spinner("🔍 ANALYZING EVIDENCE..."):
            # Get full analysis
            full_response = crime_analyzer.analyze(prompt)
            
            # Extract recommendations
            recommendations = extract_recommendations(full_response)
            
            # Generate short summary
            short_summary = generate_short_summary(full_response)
            
            # Display short summary
            st.markdown(short_summary)
            
            # Show recommendations
            if recommendations:
                recs_html = "<br>".join([f"• {r}" for r in recommendations])
                st.markdown(f"""
                <div class="recommendation-box">
                <strong>💡 INVESTIGATIVE ACTIONS:</strong><br><br>
                {recs_html}
                </div>
                """, unsafe_allow_html=True)
            
            # Store in session with details
            new_idx = len(st.session_state.messages)
            st.session_state.messages.append({
                "role": "assistant",
                "content": short_summary,
                "full_response": full_response,
                "recommendations": recommendations,
                "has_details": True
            })
            
            # Show immediate button
            if st.button("🔍 VIEW FULL ANALYSIS", key=f"detail_{new_idx}"):
                st.session_state.show_details[new_idx] = True
                st.rerun()

# Clear button
if st.session_state.messages:
    col1, col2 = st.columns([4, 1])
    with col2:
        if st.button("🗑️ CLEAR LOG", use_container_width=True):
            st.session_state.messages = []
            st.session_state.show_details = {}
            st.rerun()

# Quick examples
with st.expander("💡 QUERY EXAMPLES"):
    st.markdown("""
    **SUSPECT IDENTIFICATION:**
    - "Who is the suspect?"
    - "Identify potential perpetrators"
    
    **VICTIMOLOGY:**
    - "Why was the victim targeted?"
    - "Analyze victim background"
    
    **FORENSIC ANALYSIS:**
    - "What evidence do we have?"
    - "Evaluate forensic intelligence"
    
    **CASE LINKAGE:**
    - "Are these cases connected?"
    - "Find behavioral patterns"
    
    **INVESTIGATION STRATEGY:**
    - "Case is stuck, recommend next steps"
    - "What evidence gaps exist?"
    """)