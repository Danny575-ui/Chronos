import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import streamlit as st
import networkx as nx
from networkx.readwrite import json_graph
import json
from chronos.config import DATA_DIR
import matplotlib.pyplot as plt

st.set_page_config(page_title="Evidence Network", layout="wide")

# Detective Analyst Professional Theme (matching Chat.py)
st.markdown("""
<style>
    .stApp {
        background: linear-gradient(135deg, #2c3e50 0%, #34495e 100%);
    }
    
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1e2936 0%, #2c3e50 100%);
        border-right: 2px solid #3498db;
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
    
    /* Metrics - Investigation stats */
    .stMetric {
        background: linear-gradient(135deg, #374151 0%, #1f2937 100%);
        padding: 20px;
        border-radius: 12px;
        border: 2px solid #4b5563;
        box-shadow: 0 0 20px rgba(59, 130, 246, 0.2);
    }
    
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
        border: 2px solid #374151;
        border-radius: 10px;
    }
    
    .stDataFrame tbody tr {
        background-color: #374151;
    }
    
    .stDataFrame thead tr th {
        background-color: #1f2937;
        color: #fbbf24 !important;
    }
    
    /* Expanders */
    .streamlit-expanderHeader {
        background: linear-gradient(135deg, #374151 0%, #1f2937 100%);
        color: #fbbf24 !important;
        border-radius: 8px;
        border: 2px solid #4b5563;
        padding: 12px;
        font-weight: 600;
    }
    
    /* Slider */
    .stSlider {
        color: #60a5fa !important;
    }
    
    /* Selectbox */
    .stSelectbox {
        color: #f3f4f6 !important;
    }
    
    /* Multiselect */
    .stMultiSelect {
        color: #f3f4f6 !important;
    }
</style>
""", unsafe_allow_html=True)

st.title("🕸️ EVIDENCE NETWORK ANALYSIS")
st.caption("Entity Relationship Intelligence System")

# Load graph
graph_path = DATA_DIR / "graph.json"

if not graph_path.exists():
    st.warning("⚠️ NO NETWORK DATA FOUND")
    st.info("👈 Return to Chat and upload case files to build evidence network")
    st.stop()

try:
    with open(graph_path, 'r') as f:
        g_json = json.load(f)
    G = json_graph.node_link_graph(g_json)
except Exception as e:
    st.error(f"❌ NETWORK LOADING ERROR: {e}")
    st.stop()

# Graph statistics
st.subheader("📊 NETWORK INTELLIGENCE")
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("TOTAL ENTITIES", G.number_of_nodes())
with col2:
    st.metric("CONNECTIONS", G.number_of_edges())
with col3:
    st.metric("CLUSTERS", nx.number_weakly_connected_components(G))
with col4:
    persons = len([n for n in G.nodes() if G.nodes[n].get('type') == 'person'])
    st.metric("PERSONS", persons)

st.markdown("---")

# Sidebar settings
st.sidebar.subheader("🎨 NETWORK CONTROLS")
max_nodes = st.sidebar.slider("Entity Limit", 10, 200, 50)
layout_type = st.sidebar.selectbox("Layout Engine", ["Spring", "Circular", "Kamada-Kawai", "Random"])
node_size = st.sidebar.slider("Node Size", 100, 1000, 400)

# Filter by entity type
st.sidebar.subheader("🔍 ENTITY FILTER")
entity_types = set([G.nodes[n].get('type', 'unknown') for n in G.nodes()])
selected_types = st.sidebar.multiselect("Show Types", list(entity_types), default=list(entity_types))

# Sample and filter nodes
if G.number_of_nodes() > max_nodes:
    filtered_nodes = [n for n in G.nodes() if G.nodes[n].get('type', 'unknown') in selected_types]
    nodes = filtered_nodes[:max_nodes]
    H = G.subgraph(nodes)
    st.info(f"📍 Displaying {len(nodes)} of {G.number_of_nodes()} entities")
else:
    filtered_nodes = [n for n in G.nodes() if G.nodes[n].get('type', 'unknown') in selected_types]
    H = G.subgraph(filtered_nodes)

if H.number_of_nodes() == 0:
    st.warning("⚠️ NO ENTITIES MATCH FILTER CRITERIA")
    st.stop()

# Choose layout
st.subheader("🗺️ NETWORK VISUALIZATION")
with st.spinner("GENERATING NETWORK TOPOLOGY..."):
    if layout_type == "Spring":
        pos = nx.spring_layout(H, k=0.5, iterations=50, seed=42)
    elif layout_type == "Circular":
        pos = nx.circular_layout(H)
    elif layout_type == "Kamada-Kawai":
        pos = nx.kamada_kawai_layout(H)
    else:
        pos = nx.random_layout(H, seed=42)

# Draw graph with detective theme
fig, ax = plt.subplots(figsize=(20, 15), facecolor='#2c3e50')
ax.set_facecolor('#34495e')

# Color nodes by type - Investigation colors
node_colors = []
for node in H.nodes():
    node_type = H.nodes[node].get('type', 'unknown')
    if node_type == 'person':
        node_colors.append('#ef4444')  # Red - Suspect
    elif node_type == 'location':
        node_colors.append('#3b82f6')  # Blue - Location
    elif node_type == 'vehicle':
        node_colors.append('#f59e0b')  # Amber - Vehicle
    elif node_type == 'date':
        node_colors.append('#10b981')  # Green - Time
    elif node_type == 'evidence':
        node_colors.append('#8b5cf6')  # Purple - Evidence
    else:
        node_colors.append('#6b7280')  # Gray - Other

# Draw network
nx.draw_networkx_nodes(H, pos, node_color=node_colors, node_size=node_size, 
                       alpha=0.9, ax=ax, edgecolors='#fbbf24', linewidths=3)
nx.draw_networkx_edges(H, pos, edge_color='#60a5fa', alpha=0.3, arrows=True, 
                       arrowsize=20, width=2.5, ax=ax, arrowstyle='->', connectionstyle='arc3,rad=0.1')
nx.draw_networkx_labels(H, pos, font_size=10, font_weight='bold', 
                        font_color='#f3f4f6', ax=ax)

ax.axis('off')
ax.set_title("INVESTIGATION NETWORK TOPOLOGY", fontsize=28, fontweight='bold', 
             color='#fbbf24', pad=25, family='monospace')

st.pyplot(fig)

# Legend
st.markdown("### 🎨 ENTITY CLASSIFICATION")
col1, col2, col3, col4, col5 = st.columns(5)
with col1:
    st.markdown("🔴 **PERSON**")
with col2:
    st.markdown("🔵 **LOCATION**")
with col3:
    st.markdown("🟠 **VEHICLE**")
with col4:
    st.markdown("🟢 **TIME/DATE**")
with col5:
    st.markdown("🟣 **EVIDENCE**")

st.markdown("---")

# Entity details table
st.subheader("📋 ENTITY INTELLIGENCE DATABASE")

# Prepare data for table
entity_data = []
for node in list(H.nodes())[:100]:
    entity_data.append({
        "Entity": G.nodes[node].get('text', node)[:50],
        "Type": G.nodes[node].get('type', 'unknown').upper(),
        "Links": G.degree(node),
        "Source": G.nodes[node].get('source_doc', 'N/A')
    })

st.dataframe(entity_data, use_container_width=True, height=400)

# Network analysis
st.markdown("---")
st.subheader("🔍 NETWORK INTELLIGENCE ANALYSIS")

col1, col2 = st.columns(2)

with col1:
    st.markdown("**HIGH-PRIORITY ENTITIES** (Most Connected)")
    degrees = dict(G.degree())
    top_entities = sorted(degrees.items(), key=lambda x: x[1], reverse=True)[:10]
    for i, (node, degree) in enumerate(top_entities, 1):
        node_text = G.nodes[node].get('text', node)[:40]
        node_type = G.nodes[node].get('type', 'unknown').upper()
        st.write(f"{i}. **{node_text}** ({node_type}) — {degree} connections")

with col2:
    st.markdown("**ENTITY DISTRIBUTION**")
    type_counts = {}
    for node in G.nodes():
        node_type = G.nodes[node].get('type', 'unknown').upper()
        type_counts[node_type] = type_counts.get(node_type, 0) + 1
    
    for entity_type, count in sorted(type_counts.items(), key=lambda x: x[1], reverse=True):
        percentage = (count / G.number_of_nodes()) * 100
        st.write(f"**{entity_type}**: {count} ({percentage:.1f}%)")