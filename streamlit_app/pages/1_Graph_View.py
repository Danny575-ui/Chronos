import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import streamlit as st
import networkx as nx
from networkx.readwrite import json_graph
import json
from chronos.config import DATA_DIR
import matplotlib.pyplot as plt

st.set_page_config(page_title="Knowledge Graph", layout="wide")

st.title("🕸️ Investigation Knowledge Graph")
st.caption("Visual network of entities and relationships from case files")

# Load graph
graph_path = DATA_DIR / "graph.json"

if not graph_path.exists():
    st.warning("⚠️ No graph data found. Upload case files to build the knowledge graph.")
    st.info("👈 Go to Chat page and upload files first")
    st.stop()

try:
    with open(graph_path, 'r') as f:
        g_json = json.load(f)
    G = json_graph.node_link_graph(g_json)
except Exception as e:
    st.error(f"Error loading graph: {e}")
    st.stop()

# Graph statistics
st.subheader("📊 Graph Statistics")
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Total Entities", G.number_of_nodes())
with col2:
    st.metric("Total Relationships", G.number_of_edges())
with col3:
    st.metric("Connected Components", nx.number_weakly_connected_components(G))
with col4:
    # Count by type
    persons = len([n for n in G.nodes() if G.nodes[n].get('type') == 'person'])
    st.metric("Persons", persons)

st.markdown("---")

# Sidebar settings
st.sidebar.subheader("🎨 Visualization Settings")
max_nodes = st.sidebar.slider("Max nodes to display", 10, 200, 50)
layout_type = st.sidebar.selectbox("Layout Algorithm", ["Spring", "Circular", "Kamada-Kawai", "Random"])
node_size = st.sidebar.slider("Node Size", 100, 1000, 300)

# Filter by entity type
st.sidebar.subheader("🔍 Filter by Type")
entity_types = set([G.nodes[n].get('type', 'unknown') for n in G.nodes()])
selected_types = st.sidebar.multiselect("Show entity types", list(entity_types), default=list(entity_types))

# Sample and filter nodes
if G.number_of_nodes() > max_nodes:
    # Filter by selected types first
    filtered_nodes = [n for n in G.nodes() if G.nodes[n].get('type', 'unknown') in selected_types]
    nodes = filtered_nodes[:max_nodes]
    H = G.subgraph(nodes)
    st.info(f"Showing {len(nodes)} of {G.number_of_nodes()} entities (filtered by type)")
else:
    filtered_nodes = [n for n in G.nodes() if G.nodes[n].get('type', 'unknown') in selected_types]
    H = G.subgraph(filtered_nodes)

if H.number_of_nodes() == 0:
    st.warning("No entities match the selected filters")
    st.stop()

# Choose layout
st.subheader("🗺️ Network Visualization")
with st.spinner("Generating graph layout..."):
    if layout_type == "Spring":
        pos = nx.spring_layout(H, k=0.5, iterations=50, seed=42)
    elif layout_type == "Circular":
        pos = nx.circular_layout(H)
    elif layout_type == "Kamada-Kawai":
        pos = nx.kamada_kawai_layout(H)
    else:
        pos = nx.random_layout(H, seed=42)

# Draw graph
fig, ax = plt.subplots(figsize=(18, 14))
ax.set_facecolor('#f5f7fa')
fig.patch.set_facecolor('#f5f7fa')

# Color nodes by type
node_colors = []
for node in H.nodes():
    node_type = H.nodes[node].get('type', 'unknown')
    if node_type == 'person':
        node_colors.append('#e74c3c')  # Red
    elif node_type == 'location':
        node_colors.append('#3498db')  # Blue
    elif node_type == 'vehicle':
        node_colors.append('#f39c12')  # Orange
    elif node_type == 'date':
        node_colors.append('#2ecc71')  # Green
    else:
        node_colors.append('#95a5a6')  # Gray

# Draw components
nx.draw_networkx_nodes(H, pos, node_color=node_colors, node_size=node_size, alpha=0.9, ax=ax)
nx.draw_networkx_edges(H, pos, edge_color='#7f8c8d', alpha=0.3, arrows=True, 
                       arrowsize=15, width=1.5, ax=ax)
nx.draw_networkx_labels(H, pos, font_size=9, font_weight='bold', font_color='#2c3e50', ax=ax)

ax.axis('off')
ax.set_title("Entity Relationship Network", fontsize=20, fontweight='bold', color='#2c3e50', pad=20)

st.pyplot(fig)

# Legend
st.markdown("### 🎨 Entity Type Legend")
col1, col2, col3, col4, col5 = st.columns(5)
with col1:
    st.markdown("🔴 **Person**")
with col2:
    st.markdown("🔵 **Location**")
with col3:
    st.markdown("🟠 **Vehicle**")
with col4:
    st.markdown("🟢 **Date/Time**")
with col5:
    st.markdown("⚪ **Other**")

st.markdown("---")

# Entity details table
st.subheader("📋 Entity Details")

# Prepare data for table
entity_data = []
for node in list(H.nodes())[:100]:  # Limit to 100 for performance
    entity_data.append({
        "Entity": G.nodes[node].get('text', node)[:50],
        "Type": G.nodes[node].get('type', 'unknown'),
        "Connections": G.degree(node),
        "Source Doc": G.nodes[node].get('source_doc', 'N/A')
    })

st.dataframe(entity_data, use_container_width=True, height=400)

# Network analysis
st.markdown("---")
st.subheader("🔍 Network Analysis")

col1, col2 = st.columns(2)

with col1:
    st.markdown("**Most Connected Entities**")
    # Get top 10 by degree
    degrees = dict(G.degree())
    top_entities = sorted(degrees.items(), key=lambda x: x[1], reverse=True)[:10]
    for i, (node, degree) in enumerate(top_entities, 1):
        node_text = G.nodes[node].get('text', node)[:40]
        node_type = G.nodes[node].get('type', 'unknown')
        st.write(f"{i}. **{node_text}** ({node_type}) - {degree} connections")

with col2:
    st.markdown("**Entity Type Distribution**")
    type_counts = {}
    for node in G.nodes():
        node_type = G.nodes[node].get('type', 'unknown')
        type_counts[node_type] = type_counts.get(node_type, 0) + 1
    
    for entity_type, count in sorted(type_counts.items(), key=lambda x: x[1], reverse=True):
        st.write(f"**{entity_type.title()}**: {count}")