import streamlit as st

st.set_page_config(page_title="Chronos", layout="wide")

st.title("🔍 Chronos Investigation System")
st.subheader("Professional 4-Layer Criminal Investigation AI")

st.markdown("""
### 🎯 How It Works

Chronos uses a professional **4-layer investigation methodology**:

**🔵 Layer 1: Proximity Analysis**
- Identifies people near victim/location/time
- Physical evidence connections

**🟣 Layer 2: Motive Analysis**
- Financial motives (robbery, inheritance)
- Personal motives (revenge, jealousy)
- Opportunity assessment

**🟠 Layer 3: Contradiction Detection**
- Alibi inconsistencies
- Timeline contradictions
- Impossible locations (person at 2 places at once)

**🔴 Layer 4: Cross-Case Pattern Analysis**
- Similar MO from other cases
- Repeat offenders
- Pattern matching

### 🚀 Quick Start
1. **Upload case files** (sidebar → Chat page)
2. **Select investigation mode** (Quick or 4-Layer)
3. **Ask questions** about suspects, motives, evidence

### 📊 Navigation
Use the sidebar to access:
- **Chat**: Main investigation interface
- **Graph View**: Visualize entity relationships
""")

st.info("👈 Go to **Chat** in the sidebar to start investigating")