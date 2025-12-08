import streamlit as st

st.set_page_config(page_title="Chronos Command Center", layout="wide")

# Detective Analyst Professional Theme (matching other pages)
st.markdown("""
<style>
    .stApp {
        background: linear-gradient(135deg, #2c3e50 0%, #34495e 100%);
    }
    
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1e2936 0%, #2c3e50 100%);
        border-right: 2px solid #3b82f6;
    }
    
    [data-testid="stSidebar"] * {
        color: #ecf0f1 !important;
    }
    
    h1 {
        color: #fbbf24 !important;
        font-weight: 700;
        text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.5);
    }
    
    h2, h3, h4, h5, h6 {
        color: #60a5fa !important;
        font-weight: 600;
    }
    
    p, div, span, li {
        color: #f3f4f6 !important;
    }
    
    /* Feature cards - Investigation briefing style */
    .feature-card {
        background: linear-gradient(135deg, #374151 0%, #1f2937 100%);
        padding: 28px;
        border-radius: 12px;
        border: 2px solid #4b5563;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.3);
        margin: 15px 0;
    }
    
    .feature-card:hover {
        border-color: #3b82f6;
        box-shadow: 0 0 25px rgba(59, 130, 246, 0.3);
        transform: translateY(-2px);
        transition: all 0.3s ease;
    }
    
    .feature-card h3 {
        color: #fbbf24 !important;
        border-bottom: 2px solid #4b5563;
        padding-bottom: 10px;
        margin-bottom: 15px;
    }
    
    .feature-card ul, .feature-card ol {
        color: #e5e7eb !important;
        line-height: 1.8;
    }
    
    .feature-card li {
        margin-bottom: 8px;
    }
    
    .feature-card strong {
        color: #60a5fa !important;
    }
    
    /* Hero section - Command center header */
    .hero-section {
        background: linear-gradient(135deg, #1e3a8a 0%, #1e40af 100%);
        border: 3px solid #3b82f6;
        box-shadow: 0 0 40px rgba(59, 130, 246, 0.4);
        padding: 50px;
        border-radius: 15px;
        text-align: center;
        margin-bottom: 30px;
    }
    
    .hero-section h1 {
        color: #fbbf24 !important;
        font-size: 3.5rem;
        margin-bottom: 15px;
        text-transform: uppercase;
        letter-spacing: 3px;
        font-family: 'Courier New', monospace;
    }
    
    .hero-section p {
        color: #e5e7eb !important;
        font-size: 1.3rem;
        letter-spacing: 1px;
    }
    
    /* Status indicators */
    .stSuccess {
        background-color: #064e3b;
        color: #6ee7b7 !important;
        border-left: 5px solid #10b981;
    }
    
    .stError {
        background-color: #7f1d1d;
        color: #fca5a5 !important;
        border-left: 5px solid #ef4444;
    }
    
    .stWarning {
        background-color: #78350f;
        color: #fcd34d !important;
        border-left: 5px solid #f59e0b;
    }
    
    .stInfo {
        background-color: #1e3a8a;
        color: #93c5fd !important;
        border-left: 5px solid #3b82f6;
    }
</style>
""", unsafe_allow_html=True)

# Hero Section - Command Center
st.markdown("""
<div class="hero-section">
    <h1>🔍 CHRONOS</h1>
    <p>CRIMINAL INVESTIGATION ANALYSIS PLATFORM</p>
</div>
""", unsafe_allow_html=True)

# Main content
col1, col2 = st.columns(2)

with col1:
    st.markdown("""
    <div class="feature-card">
        <h3>⚡ SYSTEM CAPABILITIES</h3>
        <p>Advanced investigative intelligence system utilizing:</p>
        <ul>
            <li><strong>Crime Scene Forensics</strong> — Physical & digital evidence analysis</li>
            <li><strong>Victimology Profiling</strong> — Target identification & risk assessment</li>
            <li><strong>Behavioral Analysis</strong> — Offender psychology & profiling</li>
            <li><strong>Case Linkage Intelligence</strong> — MO pattern recognition</li>
            <li><strong>Geographic Profiling</strong> — Spatial crime analysis</li>
            <li><strong>Forensic Correlation</strong> — Cross-case evidence matching</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    <div class="feature-card">
        <h3>📋 OPERATIONAL PROTOCOL</h3>
        <ol>
            <li><strong>CASE INTAKE:</strong> Navigate to Chat → Upload case files (PDF/TXT)</li>
            <li><strong>EVIDENCE ANALYSIS:</strong> Query AI for suspect identification & evidence evaluation</li>
            <li><strong>NETWORK REVIEW:</strong> Access Graph View for entity relationship mapping</li>
            <li><strong>ACTION PLANNING:</strong> Receive prioritized investigative recommendations</li>
        </ol>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="feature-card">
        <h3>💬 QUERY INTERFACE GUIDE</h3>
        <p><strong>Intelligence Query Examples:</strong></p>
        <ul>
            <li><strong>"Identify suspects"</strong> → Suspect analysis with evidence correlation</li>
            <li><strong>"Victim targeting analysis"</strong> → Victimology assessment</li>
            <li><strong>"Evidence evaluation"</strong> → Forensic intelligence report</li>
            <li><strong>"Case linkage analysis"</strong> → Cross-case pattern detection</li>
            <li><strong>"Investigative recommendations"</strong> → Strategic action planning</li>
        </ul>
        <p><strong>Response Protocol:</strong></p>
        <ul>
            <li>Brief 2-3 line executive summary</li>
            <li>Prioritized investigative actions</li>
            <li>"VIEW FULL ANALYSIS" for complete intelligence report</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    <div class="feature-card">
        <h3>🛠️ TECHNICAL CAPABILITIES</h3>
        <ul>
            <li><strong>OCR Processing:</strong> Scanned document & image text extraction</li>
            <li><strong>Advanced NER:</strong> Entity extraction (persons, locations, vehicles, dates, evidence)</li>
            <li><strong>Network Intelligence:</strong> Dynamic relationship mapping & analysis</li>
            <li><strong>Multi-Case Correlation:</strong> Behavioral pattern & MO linkage</li>
            <li><strong>Strategic Recommendations:</strong> AI-generated investigative actions</li>
            <li><strong>Evidence Intelligence:</strong> Cross-case forensic correlation</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)

st.markdown("---")

# System status - Investigation readiness
st.subheader("📊 SYSTEM STATUS")

col1, col2, col3 = st.columns(3)

with col1:
    try:
        from chronos.config import FAISS_INDEX_PATH
        if FAISS_INDEX_PATH.exists():
            st.success("✅ EVIDENCE DATABASE: ONLINE")
        else:
            st.warning("⚠️ EVIDENCE DATABASE: EMPTY")
    except:
        st.error("❌ EVIDENCE DATABASE: ERROR")

with col2:
    try:
        from chronos.config import DATA_DIR
        graph_path = DATA_DIR / "graph.json"
        if graph_path.exists():
            st.success("✅ NETWORK INTELLIGENCE: ACTIVE")
        else:
            st.warning("⚠️ NETWORK INTELLIGENCE: STANDBY")
    except:
        st.error("❌ NETWORK INTELLIGENCE: ERROR")

with col3:
    import requests
    try:
        response = requests.get("http://localhost:11434/api/tags", timeout=2)
        if response.status_code == 200:
            st.success("✅ AI ANALYSIS ENGINE: OPERATIONAL")
        else:
            st.error("❌ AI ANALYSIS ENGINE: ERROR")
    except:
        st.error("❌ AI ANALYSIS ENGINE: OFFLINE")

st.markdown("---")

st.info("👈 **COMMAND CENTER NAVIGATION** — Use sidebar to access Chat, Evidence Network, or return to Home")