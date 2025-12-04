import re
from typing import List, Dict
PERSON_PAT = re.compile(r"\b([A-Z][a-z]+\s[A-Z][a-z]+)\b")
VEHICLE_PAT = re.compile(r"\b(VIN\s*[A-Z0-9]+|license\s*plate\s*[:#]?\s*[A-Z0-9-]+)\b", re.I)
DATE_PAT = re.compile(r"\b(\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\b\w+\s\d{1,2},\s\d{4})\b")
def extract_entities(text: str) -> List[Dict]:
    entities = []
    for m in PERSON_PAT.finditer(text):
        entities.append({"type": "person", "text": m.group(1), "span": m.span()})
    for m in VEHICLE_PAT.finditer(text):
        entities.append({"type": "vehicle", "text": m.group(0), "span": m.span()})
    for m in DATE_PAT.finditer(text):
        entities.append({"type": "date", "text": m.group(0), "span": m.span()})
    return entities
