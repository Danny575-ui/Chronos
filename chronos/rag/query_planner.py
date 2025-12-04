from .retriever import Retriever
class QueryPlanner:
    def __init__(self, retriever: Retriever, graph_builder):
        self.retriever = retriever
        self.graph_builder = graph_builder
    def plan(self, query: str):
        hits = self.retriever.retrieve(query, k=8)
        return {"query": query, "hits": hits, "neigh": []}
