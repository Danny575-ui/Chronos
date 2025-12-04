import streamlit as st
import json
from chronos.config import DATA_DIR
from networkx.readwrite import json_graph
import networkx as nx

def app():
    st.header('Knowledge Graph — Snapshot View')
    graph_path = DATA_DIR / 'graph.json'
    if not graph_path.exists():
        st.warning('No graph found. Run examples/build_index.py to create graph.')
        return
    g = json.load(open(graph_path))
    G = json_graph.node_link_graph(g)
    st.write(f'Nodes: {G.number_of_nodes()}, Edges: {G.number_of_edges()}')
    # show simple statistics and first nodes
    with st.expander('Graph statistics'):
        st.write(nx.info(G))
    sample = list(G.nodes())[:30]
    H = G.subgraph(sample)
    st.json(json_graph.node_link_data(H))
