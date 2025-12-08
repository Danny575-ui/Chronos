"""
Semantic Graph Builder using Embeddings
Builds intelligent relationships using semantic similarity
"""
import networkx as nx
from typing import List, Dict
import numpy as np


class SemanticGraphBuilder:
    """
    Enhanced graph builder with semantic relationship detection
    """
    
    def __init__(self, embedder=None):
        self.G = nx.MultiDiGraph()
        self.embedder = embedder
    
    def add_entity(self, entity_id: str, entity_type: str, props: Dict):
        """Add or update entity node"""
        if not self.G.has_node(entity_id):
            self.G.add_node(entity_id, type=entity_type, **props)
        else:
            self.G.nodes[entity_id].update(props)
    
    def add_semantic_relation(self, src: str, dst: str, rel_type: str, 
                             confidence: float = 1.0, props: Dict = None):
        """
        Add relationship with type and confidence score
        """
        props = props or {}
        props['confidence'] = confidence
        self.G.add_edge(src, dst, key=rel_type, type=rel_type, **props)
    
    def build_from_documents(self, docs: List[Dict]):
        """
        Build graph from documents with semantic relationship detection
        docs: list of {'doc_id', 'text', 'entities', 'relationships', 'metadata'}
        """
        for doc in docs:
            doc_id = doc.get('doc_id')
            entities = doc.get('entities', [])
            relationships = doc.get('relationships', [])
            
            # Add entities as nodes
            for idx, ent in enumerate(entities):
                eid = f"{doc_id}::ent{idx}"
                self.add_entity(
                    eid, 
                    ent.get('type'),
                    {
                        "text": ent.get('text'),
                        "source_doc": doc_id,
                        "label": ent.get('label', '')
                    }
                )
            
            # Add extracted relationships (from spaCy or other NER)
            for rel in relationships:
                src_text = rel.get('subject')
                dst_text = rel.get('object')
                rel_type = rel.get('type', 'RELATED')
                
                # Find entity IDs matching the text
                src_id = self._find_entity_by_text(doc_id, src_text, entities)
                dst_id = self._find_entity_by_text(doc_id, dst_text, entities)
                
                if src_id and dst_id:
                    self.add_semantic_relation(
                        src_id, dst_id, rel_type,
                        confidence=0.9,
                        props={"relation_text": rel.get('relation', '')}
                    )
            
            # Semantic co-occurrence (only for entities that appear close together)
            self._add_proximity_relationships(doc_id, entities, doc.get('text', ''))
    
    def _find_entity_by_text(self, doc_id: str, text: str, entities: List[Dict]) -> str:
        """Find entity ID by matching text"""
        for idx, ent in enumerate(entities):
            if ent.get('text', '').lower() == text.lower():
                return f"{doc_id}::ent{idx}"
        return None
    
    def _add_proximity_relationships(self, doc_id: str, entities: List[Dict], text: str):
        """
        Add relationships based on proximity in text
        Uses character positions to determine if entities are nearby
        """
        # Sort entities by position
        positioned_entities = [
            (idx, ent) for idx, ent in enumerate(entities)
            if 'span' in ent
        ]
        positioned_entities.sort(key=lambda x: x[1]['span'][0])
        
        # Connect entities within proximity window
        proximity_window = 200  # characters
        
        for i in range(len(positioned_entities)):
            idx_i, ent_i = positioned_entities[i]
            pos_i = ent_i['span'][0]
            
            for j in range(i + 1, len(positioned_entities)):
                idx_j, ent_j = positioned_entities[j]
                pos_j = ent_j['span'][0]
                
                # If within window, add proximity relationship
                if abs(pos_j - pos_i) <= proximity_window:
                    src_id = f"{doc_id}::ent{idx_i}"
                    dst_id = f"{doc_id}::ent{idx_j}"
                    
                    # Determine relationship type based on entity types
                    rel_type = self._infer_relationship_type(
                        ent_i.get('type'), 
                        ent_j.get('type'),
                        text[min(pos_i, pos_j):max(pos_i, pos_j) + 100]
                    )
                    
                    self.add_semantic_relation(
                        src_id, dst_id, rel_type,
                        confidence=0.5,  # Lower confidence for proximity
                        props={"distance": abs(pos_j - pos_i)}
                    )
                else:
                    break  # Too far apart
    
    def _infer_relationship_type(self, type1: str, type2: str, context: str) -> str:
        """
        Infer relationship type based on entity types and context
        """
        context_lower = context.lower()
        
        # Person-Person relationships
        if type1 == 'person' and type2 == 'person':
            if any(word in context_lower for word in ['killed', 'murdered', 'shot', 'stabbed']):
                return 'SUSPECT-VICTIM'
            elif any(word in context_lower for word in ['witnessed', 'saw', 'observed']):
                return 'WITNESS'
            elif any(word in context_lower for word in ['worked', 'colleague', 'employee']):
                return 'COLLEAGUE'
            elif any(word in context_lower for word in ['family', 'brother', 'sister', 'father', 'mother']):
                return 'FAMILY'
            elif any(word in context_lower for word in ['friend', 'knew', 'associated']):
                return 'KNOWS'
            else:
                return 'CO-MENTIONED'
        
        # Person-Location
        elif type1 == 'person' and type2 == 'location':
            if any(word in context_lower for word in ['at', 'in', 'near', 'located']):
                return 'PRESENT_AT'
            elif any(word in context_lower for word in ['lives', 'resides', 'home']):
                return 'RESIDES_AT'
            else:
                return 'ASSOCIATED_WITH_LOCATION'
        
        # Person-Organization
        elif type1 == 'person' and type2 == 'organization':
            if any(word in context_lower for word in ['works', 'employed', 'employee']):
                return 'EMPLOYED_BY'
            elif any(word in context_lower for word in ['owns', 'owner', 'founded']):
                return 'OWNS'
            else:
                return 'ASSOCIATED_WITH_ORG'
        
        # Person-Vehicle
        elif type1 == 'person' and 'vehicle' in type2:
            if any(word in context_lower for word in ['owns', 'owned', 'registered']):
                return 'OWNS_VEHICLE'
            elif any(word in context_lower for word in ['driving', 'drove', 'was in']):
                return 'USED_VEHICLE'
            else:
                return 'ASSOCIATED_WITH_VEHICLE'
        
        # Person-Weapon
        elif type1 == 'person' and type2 == 'weapon':
            if any(word in context_lower for word in ['used', 'fired', 'wielded']):
                return 'USED_WEAPON'
            elif any(word in context_lower for word in ['owned', 'possessed']):
                return 'OWNED_WEAPON'
            else:
                return 'ASSOCIATED_WITH_WEAPON'
        
        # Person-Evidence
        elif type1 == 'person' and type2 == 'evidence':
            return 'LINKED_TO_EVIDENCE'
        
        # Default
        return 'CO-OCCURRED'
    
    def get_entity_neighbors(self, entity_id: str, rel_types: List[str] = None) -> List[Dict]:
        """
        Get neighbors of an entity, optionally filtered by relationship type
        """
        if entity_id not in self.G:
            return []
        
        neighbors = []
        for neighbor in self.G.neighbors(entity_id):
            # Get all edges between entity and neighbor
            edges = self.G.get_edge_data(entity_id, neighbor)
            
            for key, edge_data in edges.items():
                rel_type = edge_data.get('type', 'unknown')
                
                if rel_types is None or rel_type in rel_types:
                    neighbors.append({
                        'entity_id': neighbor,
                        'entity_data': self.G.nodes[neighbor],
                        'relationship': rel_type,
                        'confidence': edge_data.get('confidence', 1.0),
                        'props': edge_data
                    })
        
        return neighbors
    
    def find_paths(self, start_entity: str, end_entity: str, max_length: int = 3) -> List[List]:
        """
        Find paths between two entities in the graph
        Useful for discovering connections between suspects and victims
        """
        if start_entity not in self.G or end_entity not in self.G:
            return []
        
        try:
            paths = list(nx.all_simple_paths(
                self.G, start_entity, end_entity, cutoff=max_length
            ))
            return paths[:10]  # Limit to top 10 paths
        except:
            return []
    
    def to_networkx(self):
        """Return the NetworkX graph"""
        return self.G