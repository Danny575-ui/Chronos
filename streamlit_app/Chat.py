import streamlit as st
from chronos.embeddings.sentence_transformer_embedder import SentenceTransformerEmbedder
from chronos.vectorstore.faiss_hnsw import FaissHNSW
from chronos.rag.retriever import Retriever
from chronos.rag.reasoner import Reasoner, SimpleReasoner
from chronos.config import FAISS_INDEX_PATH, EMBEDDING_DIM


def load_vectorstore():
    try:
        store = FaissHNSW.load(dim=EMBEDDING_DIM, index_path=str(FAISS_INDEX_PATH))
        return store
    except Exception as e:
        st.error(f"Could not load vector store: {e}")
        return None


def app():
    st.set_page_config(page_title="Chronos - Investigation Chat", layout="wide")
    
    # Dark theme CSS for police terminal style
    st.markdown("""
    <style>
        .stApp {
            background-color: #0a0e27;
            color: #00ff41;
        }
        .chat-message {
            padding: 1rem;
            border-radius: 0.5rem;
            margin: 0.5rem 0;
            border: 1px solid #00ff41;
            background: rgba(0, 255, 65, 0.05);
        }
        .user-message {
            border-color: #00d4ff;
            background: rgba(0, 212, 255, 0.05);
        }
        h1, h2, h3 {
            color: #00ff41 !important;
            text-shadow: 0 0 10px #00ff41;
        }
    </style>
    """, unsafe_allow_html=True)
    
    st.title("🔍 CHRONOS INVESTIGATION TERMINAL")
    st.markdown("---")
    
    # Sidebar - LLM Selection
    st.sidebar.header("⚙️ LLM Configuration")
    
    llm_option = st.sidebar.selectbox(
        "Select LLM",
        ["Ollama (Recommended - Free)", "HuggingFace (Free, Slow)", "Simple (No AI)", "OpenAI (Paid)"],
        index=0
    )
    
    # Model selection based on LLM type
    if "Ollama" in llm_option:
        model = st.sidebar.selectbox(
            "Ollama Model",
            ["llama3.2", "mistral", "phi3", "llama2"],
            help="Run 'ollama pull llama3.2' to download"
        )
        llm_type = "ollama"
    elif "HuggingFace" in llm_option:
        model = st.sidebar.selectbox(
            "HuggingFace Model",
            ["microsoft/phi-2", "meta-llama/Llama-2-7b-chat-hf", "google/flan-t5-base"],
            help="Will download on first use (~3GB)"
        )
        llm_type = "huggingface"
    elif "OpenAI" in llm_option:
        model = st.sidebar.selectbox("OpenAI Model", ["gpt-3.5-turbo", "gpt-4"])
        llm_type = "openai"
        if not st.sidebar.text_input("OpenAI API Key", type="password"):
            st.sidebar.warning("⚠️ Enter API key to use OpenAI")
    else:
        llm_type = "simple"
        model = None
    
    st.sidebar.markdown("---")
    st.sidebar.markdown("### 📖 Quick Guide")
    st.sidebar.markdown("""
    **Ollama Setup (Easiest):**
    1. Install: [ollama.ai](https://ollama.ai)
    2. Run: `ollama pull llama3.2`
    3. Start: `ollama serve`
    
    **No LLM?** Use "Simple" mode to see retrieved evidence without AI.
    """)
    
    # Load components
    embedder = SentenceTransformerEmbedder()
    store = load_vectorstore()
    
    if store is None:
        st.error("❌ No FAISS index found. Run `python examples/build_index.py case_pdfs` first.")
        return
    
    retriever = Retriever(store, embedder)
    
    # Initialize reasoner
    try:
        if llm_type == "simple":
            reasoner = SimpleReasoner()
        else:
            reasoner = Reasoner(llm_type=llm_type, model_name=model)
        st.sidebar.success(f"✅ Using: {llm_option}")
    except Exception as e:
        st.sidebar.error(f"❌ LLM Error: {e}")
        reasoner = SimpleReasoner()
        st.sidebar.info("Falling back to Simple mode")
    
    # Chat interface
    st.header("💬 Investigation Chat")
    
    if 'history' not in st.session_state:
        st.session_state.history = []
    
    # Query input
    col1, col2 = st.columns([4, 1])
    with col1:
        query = st.text_input("🔎 Ask a question about the case:", placeholder="Who is the primary suspect?")
    with col2:
        ask_button = st.button("🚀 Ask", use_container_width=True)
    
    if ask_button and query.strip():
        with st.spinner("🔍 Searching case files..."):
            hits = retriever.retrieve(query, k=6)
        
        if not hits:
            st.warning("No relevant evidence found.")
        else:
            with st.spinner("🧠 Generating analysis..."):
                context = [(d[0], d[1]) for d in hits]
                res = reasoner.generate(query, context)
            
            st.session_state.history.append({
                "query": query,
                "answer": res.get('answer'),
                "hits": hits,
                "model": res.get('model', 'unknown')
            })
    
    # Display chat history
    st.markdown("---")
    st.subheader("📜 Investigation Log")
    
    for i, entry in enumerate(reversed(st.session_state.history)):
        # User question
        st.markdown(f"""
        <div class="chat-message user-message">
            <b>👤 INVESTIGATOR:</b> {entry['query']}
        </div>
        """, unsafe_allow_html=True)
        
        # AI answer
        st.markdown(f"""
        <div class="chat-message">
            <b>🤖 CHRONOS ({entry.get('model', 'N/A')}):</b><br>
            {entry['answer']}
        </div>
        """, unsafe_allow_html=True)
        
        # Evidence trace (expandable)
        with st.expander(f"📋 Evidence Trace #{len(st.session_state.history) - i}"):
            for j, (score, chunk) in enumerate(entry['hits'][:3], 1):
                st.markdown(f"**Source {j}:** `{chunk.get('source', 'unknown')}`")
                st.text(chunk.get('text', '')[:400] + "...")
                st.markdown(f"*Relevance: {1/(1+score):.2%}*")
                st.markdown("---")
        
        st.markdown("<br>", unsafe_allow_html=True)
    
    # Clear history button
    if st.session_state.history:
        if st.button("🗑️ Clear Investigation Log"):
            st.session_state.history = []
            st.rerun()


if __name__ == "__main__":
    app()
