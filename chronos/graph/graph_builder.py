import networkx as nx
from typing import List, Dict
class GraphBuilder:
    def __init__(self):
        self.G = nx.MultiDiGraph()
    def add_entity(self, entity_id: str, entity_type: str, props: Dict):
        if not self.G.has_node(entity_id):
            self.G.add_node(entity_id, type=entity_type, **props)
        else:
            self.G.nodes[entity_id].update(props)
    def add_relation(self, src: str, dst: str, rel_type: str, props: Dict = None):
        props = props or {}
        self.G.add_edge(src, dst, key=rel_type, type=rel_type, **props)
    def build_from_documents(self, docs: List[Dict]):
        for d in docs:
            doc_id = d.get('doc_id')
            for idx, ent in enumerate(d.get('entities', [])):
                eid = f"{doc_id}::ent{idx}"
                self.add_entity(eid, ent.get('type'), {"text": ent.get('text'), "source_doc": doc_id})
            ents = d.get('entities', [])
            for i in range(len(ents)):
                for j in range(i+1, len(ents)):
                    src = f"{doc_id}::ent{i}"
                    dst = f"{doc_id}::ent{j}"
                    self.add_relation(src, dst, "co_occurred_in_doc", {"doc": doc_id})
    def to_networkx(self):
        return self.G
