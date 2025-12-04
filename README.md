# Chronos

Chronos is a criminal-investigation RAG + Knowledge Graph system with a police-style Streamlit UI (Interrogation Terminal).

Quickstart:
1. python -m venv .venv
2. source .venv/bin/activate
3. pip install -r requirements.txt
4. place case PDFs into case_pdfs/ and run:
   python examples/build_index.py case_pdfs
5. streamlit run streamlit_app/Home.py

Set OPENAI_API_KEY to enable LLM responses.
