"""
Advanced Named Entity Recognition using spaCy
Extracts: PERSON, ORG, GPE (locations), DATE, TIME, MONEY, etc.
"""
import re
from typing import List, Dict

try:
    import spacy
    nlp = spacy.load("en_core_web_sm")
    SPACY_AVAILABLE = True
except:
    SPACY_AVAILABLE = False
    print("⚠️ spaCy not available. Run: python -m spacy download en_core_web_sm")


def extract_entities_spacy(text: str) -> List[Dict]:
    """
    Extract entities using spaCy NER
    Returns list of entities with type, text, and position
    """
    if not SPACY_AVAILABLE:
        # Fallback to basic regex
        from .entity_extractor import extract_entities
        return extract_entities(text)
    
    entities = []
    doc = nlp(text)
    
    for ent in doc.ents:
        entity = {
            "type": map_spacy_label(ent.label_),
            "text": ent.text,
            "span": (ent.start_char, ent.end_char),
            "label": ent.label_  # Original spaCy label
        }
        entities.append(entity)
    
    # Add custom patterns for criminal domain
    entities.extend(extract_custom_criminal_entities(text))
    
    return entities


def map_spacy_label(label: str) -> str:
    """
    Map spaCy labels to our criminal investigation types
    """
    mapping = {
        "PERSON": "person",
        "ORG": "organization",
        "GPE": "location",  # Geopolitical entity
        "LOC": "location",
        "DATE": "date",
        "TIME": "time",
        "MONEY": "money",
        "CARDINAL": "number",
        "ORDINAL": "number",
        "PRODUCT": "product",
        "EVENT": "event",
        "FAC": "facility",  # Buildings, airports, etc.
        "NORP": "group",  # Nationalities, religious/political groups
    }
    return mapping.get(label, label.lower())


def extract_custom_criminal_entities(text: str) -> List[Dict]:
    """
    Extract domain-specific entities for criminal investigations
    (weapons, vehicles, evidence types, etc.)
    """
    entities = []
    
    # Vehicle patterns (license plates, vehicle descriptions)
    vehicle_patterns = [
        (r"\b([A-Z]{2}-\d{2}-[A-Z]{2}-\d{4})\b", "vehicle_plate"),  # Indian plates
        (r"\blicense\s+plate[:\s]+([A-Z0-9-]+)", "vehicle_plate"),
        (r"\b(red|blue|white|black|silver)\s+(sedan|SUV|truck|car|motorcycle|bike)\b", "vehicle_description"),
    ]
    
    for pattern, entity_type in vehicle_patterns:
        for match in re.finditer(pattern, text, re.IGNORECASE):
            entities.append({
                "type": entity_type,
                "text": match.group(0),
                "span": match.span(),
                "label": "VEHICLE"
            })
    
    # Weapon patterns
    weapon_patterns = [
        r"\b(gun|firearm|pistol|rifle|revolver|weapon)\b",
        r"\b(knife|blade|dagger|machete)\b",
        r"\b(bat|club|rod|pipe|blunt\s+object)\b",
    ]
    
    for pattern in weapon_patterns:
        for match in re.finditer(pattern, text, re.IGNORECASE):
            entities.append({
                "type": "weapon",
                "text": match.group(0),
                "span": match.span(),
                "label": "WEAPON"
            })
    
    # Evidence types
    evidence_patterns = [
        r"\b(fingerprint|DNA|blood|hair|fiber|footprint|tire\s+track)\b",
        r"\b(CCTV|surveillance|footage|video|recording)\b",
        r"\b(witness\s+statement|testimony|alibi)\b",
    ]
    
    for pattern in evidence_patterns:
        for match in re.finditer(pattern, text, re.IGNORECASE):
            entities.append({
                "type": "evidence",
                "text": match.group(0),
                "span": match.span(),
                "label": "EVIDENCE"
            })
    
    # Phone numbers (Indian format)
    phone_pattern = r"\b(\+91[\s-]?)?[6-9]\d{9}\b"
    for match in re.finditer(phone_pattern, text):
        entities.append({
            "type": "phone",
            "text": match.group(0),
            "span": match.span(),
            "label": "PHONE"
        })
    
    return entities


def extract_relationships(text: str) -> List[Dict]:
    """
    Extract relationships between entities using dependency parsing
    """
    if not SPACY_AVAILABLE:
        return []
    
    relationships = []
    doc = nlp(text)
    
    # Look for subject-verb-object patterns
    for token in doc:
        if token.dep_ in ("nsubj", "nsubjpass"):  # Subject
            subject = token.text
            verb = token.head.text
            
            # Find object
            for child in token.head.children:
                if child.dep_ in ("dobj", "pobj", "attr"):
                    obj = child.text
                    
                    relationships.append({
                        "subject": subject,
                        "relation": verb,
                        "object": obj,
                        "type": classify_relationship(verb)
                    })
    
    return relationships


def classify_relationship(verb: str) -> str:
    """
    Classify relationship type based on verb
    """
    verb = verb.lower()
    
    if verb in ["killed", "murdered", "shot", "stabbed", "attacked"]:
        return "SUSPECT-VICTIM"
    elif verb in ["witnessed", "saw", "observed", "reported"]:
        return "WITNESS"
    elif verb in ["knew", "worked", "lived", "associated"]:
        return "KNOWS"
    elif verb in ["owned", "possessed", "had"]:
        return "OWNS"
    elif verb in ["called", "contacted", "met"]:
        return "CONTACTED"
    else:
        return "RELATED"


# Fallback function if spaCy not available
def extract_entities_fallback(text: str) -> List[Dict]:
    """
    Fallback to regex-based extraction if spaCy unavailable
    """
    from .entity_extractor import extract_entities
    return extract_entities(text)