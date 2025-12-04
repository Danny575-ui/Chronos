import streamlit as st

st.set_page_config(page_title="Chronos — Investigation Console", layout="wide")

st.title("🔍 Chronos — Criminal Investigation Assistant")
st.markdown("""
Chronos lets you index case files, explore the knowledge graph of entities, and ask investigative questions via a chatbot.

### 🚀 Quick Start
1. Put case PDFs in `case_pdfs/` folder
2. Run: `python examples/build_index.py case_pdfs`
3. Use the sidebar to navigate to **Chat** or **Graph Viewer**

### ⚙️ LLM Options
- **Ollama (Free)**: Best option - runs Llama locally
- **HuggingFace (Free)**: Slower without GPU
- **Simple Mode**: No AI, just retrieval
- **OpenAI (Paid)**: Best quality but costs money

### 📚 Documentation
Visit the [GitHub repository](https://github.com/yourusername/chronos) for full documentation.
""")

st.sidebar.header("📍 Navigation")
st.sidebar.info("Use the pages in the sidebar to navigate")