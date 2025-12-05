"""
4-Layer Criminal Investigation Engine
Analyzes cases using professional investigative methodology
"""
from typing import Dict, List, Any
import re
from datetime import datetime
import networkx as nx


class InvestigationEngine:
    """
    Professional 4-layer investigation system:
    Layer 1: Proximity Analysis
    Layer 2: Motive Analysis  
    Layer 3: Contradiction Detection
    Layer 4: Cross-Case Pattern Matching
    """
    
    def __init__(self, graph: nx.Graph, retriever, reasoner):
        self.graph = graph
        self.retriever = retriever
        self.reasoner = reasoner
        self.case_history = []  # Store all cases for pattern matching
    
    def investigate(self, query: str, case_context: str = None) -> Dict[str, Any]:
        """
        Run full 4-layer investigation
        Returns structured report with suspects ranked by layers
        """
        # Retrieve relevant evidence
        evidence = self.retriever.retrieve(query, k=10)
        
        # Extract case context (victim, time, location)
        case_info = self._extract_case_info(query, evidence, case_context)
        
        # Layer 1: Proximity Analysis
        layer1_suspects = self._layer1_proximity(case_info, evidence)
        
        # Layer 2: Motive Analysis
        layer2_motives = self._layer2_motives(layer1_suspects, evidence)
        
        # Layer 3: Contradiction Detection
        layer3_contradictions = self._layer3_contradictions(layer2_motives, evidence)
        
        # Layer 4: Cross-Case Patterns
        layer4_patterns = self._layer4_patterns(layer3_contradictions, evidence)
        
        # Generate final report using LLM
        report = self._generate_report(
            query, case_info, layer1_suspects, layer2_motives, 
            layer3_contradictions, layer4_patterns, evidence
        )
        
        return {
            "case_info": case_info,
            "layer1_proximity": layer1_suspects,
            "layer2_motives": layer2_motives,
            "layer3_contradictions": layer3_contradictions,
            "layer4_patterns": layer4_patterns,
            "final_report": report,
            "evidence": evidence
        }
    
    def _extract_case_info(self, query: str, evidence: List, context: str = None) -> Dict:
        """Extract victim, location, time from query and evidence"""
        info = {
            "victim": None,
            "location": None,
            "time": None,
            "crime_type": None
        }
        
        # Combine query and evidence text
        all_text = query + " "
        if context:
            all_text += context + " "
        for _, chunk in evidence[:3]:
            all_text += chunk.get('text', '') + " "
        
        # Extract victim (person mentioned with victim/killed/murdered keywords)
        victim_patterns = [
            r"victim\s+(\w+\s+\w+)",
            r"killed\s+(\w+\s+\w+)",
            r"murdered\s+(\w+\s+\w+)",
            r"death\s+of\s+(\w+\s+\w+)"
        ]
        for pat in victim_patterns:
            match = re.search(pat, all_text, re.I)
            if match:
                info["victim"] = match.group(1)
                break
        
        # Extract location
        loc_patterns = [
            r"at\s+([A-Z][a-z]+\s+[A-Z][a-z]+)",
            r"location[:\s]+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)",
            r"scene[:\s]+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)"
        ]
        for pat in loc_patterns:
            match = re.search(pat, all_text)
            if match:
                info["location"] = match.group(1)
                break
        
        # Extract time/date
        date_patterns = [
            r"\d{1,2}/\d{1,2}/\d{2,4}",
            r"\d{1,2}-\d{1,2}-\d{2,4}",
            r"(January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},?\s+\d{4}",
            r"on\s+(\w+day)",
            r"at\s+(\d{1,2}:\d{2}\s*(?:AM|PM)?)"
        ]
        for pat in date_patterns:
            match = re.search(pat, all_text, re.I)
            if match:
                info["time"] = match.group(0)
                break
        
        # Extract crime type
        if re.search(r"\b(murder|homicide|killed)\b", all_text, re.I):
            info["crime_type"] = "murder"
        elif re.search(r"\b(robbery|robbed|theft|stolen)\b", all_text, re.I):
            info["crime_type"] = "robbery"
        elif re.search(r"\b(assault|attacked|beaten)\b", all_text, re.I):
            info["crime_type"] = "assault"
        
        return info
    
    def _layer1_proximity(self, case_info: Dict, evidence: List) -> List[Dict]:
        """
        Layer 1: Identify people near victim/location/time
        """
        suspects = []
        
        # Extract all persons from evidence
        all_text = " ".join([chunk.get('text', '') for _, chunk in evidence])
        
        # Find person entities from graph
        if self.graph:
            persons = [n for n in self.graph.nodes() 
                      if self.graph.nodes[n].get('type') == 'person']
            
            for person in persons:
                person_name = self.graph.nodes[person].get('text', '')
                
                # Skip if person is the victim
                if case_info.get('victim') and person_name.lower() in case_info['victim'].lower():
                    continue
                
                # Check proximity indicators
                proximity_score = 0
                proximity_evidence = []
                
                # Check if mentioned near victim
                if case_info.get('victim'):
                    pattern = f"{person_name}.{{0,100}}{case_info['victim']}"
                    if re.search(pattern, all_text, re.I):
                        proximity_score += 3
                        proximity_evidence.append(f"Mentioned near victim")
                
                # Check if at crime location
                if case_info.get('location'):
                    pattern = f"{person_name}.{{0,100}}{case_info['location']}"
                    if re.search(pattern, all_text, re.I):
                        proximity_score += 2
                        proximity_evidence.append(f"Present at {case_info['location']}")
                
                # Check if mentioned at crime time
                if case_info.get('time'):
                    pattern = f"{person_name}.{{0,100}}{case_info['time']}"
                    if re.search(pattern, all_text, re.I):
                        proximity_score += 2
                        proximity_evidence.append(f"Present at {case_info['time']}")
                
                # Check graph connections to victim
                if case_info.get('victim'):
                    victim_nodes = [n for n in self.graph.nodes() 
                                   if case_info['victim'].lower() in self.graph.nodes[n].get('text', '').lower()]
                    for vn in victim_nodes:
                        if self.graph.has_edge(person, vn) or self.graph.has_edge(vn, person):
                            proximity_score += 4
                            proximity_evidence.append("Connected to victim in evidence")
                
                if proximity_score > 0:
                    suspects.append({
                        "name": person_name,
                        "layer": 1,
                        "score": proximity_score,
                        "evidence": proximity_evidence,
                        "risk_level": "HIGH" if proximity_score >= 5 else "MEDIUM" if proximity_score >= 3 else "LOW"
                    })
        
        # Sort by score
        suspects.sort(key=lambda x: x['score'], reverse=True)
        return suspects[:10]  # Top 10
    
    def _layer2_motives(self, layer1_suspects: List[Dict], evidence: List) -> List[Dict]:
        """
        Layer 2: Analyze motives (financial, personal, opportunity)
        """
        suspects_with_motives = []
        all_text = " ".join([chunk.get('text', '') for _, chunk in evidence])
        
        for suspect in layer1_suspects:
            name = suspect['name']
            motives = []
            motive_score = 0
            
            # Financial motive keywords
            financial_keywords = [
                r"money", r"debt", r"owe", r"inherit", r"insurance", 
                r"will", r"estate", r"robbery", r"theft", r"steal"
            ]
            for kw in financial_keywords:
                if re.search(f"{name}.{{0,150}}{kw}", all_text, re.I):
                    motives.append(f"Financial motive: {kw}")
                    motive_score += 2
            
            # Personal motive keywords
            personal_keywords = [
                r"jealous", r"affair", r"revenge", r"anger", r"hate", 
                r"argument", r"fight", r"threat", r"enemy", r"rival"
            ]
            for kw in personal_keywords:
                if re.search(f"{name}.{{0,150}}{kw}", all_text, re.I):
                    motives.append(f"Personal motive: {kw}")
                    motive_score += 2
            
            # Opportunity indicators
            opportunity_keywords = [
                r"alone", r"access", r"key", r"knew where", r"had opportunity"
            ]
            for kw in opportunity_keywords:
                if re.search(f"{name}.{{0,150}}{kw}", all_text, re.I):
                    motives.append(f"Opportunity: {kw}")
                    motive_score += 1
            
            # Combine with layer 1 score
            total_score = suspect['score'] + motive_score
            
            suspects_with_motives.append({
                **suspect,
                "layer": 2,
                "motives": motives,
                "motive_score": motive_score,
                "total_score": total_score,
                "risk_level": "CRITICAL" if total_score >= 8 else "HIGH" if total_score >= 5 else "MEDIUM"
            })
        
        suspects_with_motives.sort(key=lambda x: x['total_score'], reverse=True)
        return suspects_with_motives
    
    def _layer3_contradictions(self, layer2_suspects: List[Dict], evidence: List) -> List[Dict]:
        """
        Layer 3: Detect contradictions, alibi issues, impossible locations
        """
        suspects_with_flags = []
        all_text = " ".join([chunk.get('text', '') for _, chunk in evidence])
        
        for suspect in layer2_suspects:
            name = suspect['name']
            contradictions = []
            contradiction_score = 0
            
            # Alibi contradictions
            alibi_patterns = [
                r"{}\s+(?:said|claimed|stated).{{0,100}}(?:was|at|in)".format(name),
                r"alibi.{{0,50}}{}".format(name)
            ]
            alibi_statements = []
            for pat in alibi_patterns:
                matches = re.finditer(pat, all_text, re.I)
                for m in matches:
                    context = all_text[max(0, m.start()-100):min(len(all_text), m.end()+100)]
                    alibi_statements.append(context)
            
            if len(alibi_statements) > 1:
                contradictions.append("Multiple conflicting statements found")
                contradiction_score += 3
            
            # Impossible locations (person at 2 places at same time)
            location_pattern = r"{}\s+(?:was|at|in)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)".format(name)
            locations = re.findall(location_pattern, all_text, re.I)
            if len(set(locations)) > 2:  # More than 2 different locations mentioned
                contradictions.append(f"Mentioned at multiple locations: {', '.join(set(locations)[:3])}")
                contradiction_score += 2
            
            # Evidence contradictions
            contradiction_keywords = [
                r"but\s+evidence\s+shows",
                r"however.{{0,50}}contradicts",
                r"inconsistent",
                r"doesn't match",
                r"changed\s+story"
            ]
            for kw in contradiction_keywords:
                pattern = f"{name}.{{0,150}}{kw}"
                if re.search(pattern, all_text, re.I):
                    contradictions.append(f"Evidence contradiction: {kw}")
                    contradiction_score += 2
            
            # Suspicious behavior
            suspicious_keywords = [
                r"suspicious", r"nervous", r"fled", r"hiding", r"lied",
                r"refused\s+to\s+answer", r"destroyed\s+evidence"
            ]
            for kw in suspicious_keywords:
                if re.search(f"{name}.{{0,100}}{kw}", all_text, re.I):
                    contradictions.append(f"Suspicious behavior: {kw}")
                    contradiction_score += 1
            
            total_score = suspect.get('total_score', 0) + contradiction_score
            
            suspects_with_flags.append({
                **suspect,
                "layer": 3,
                "contradictions": contradictions,
                "contradiction_score": contradiction_score,
                "total_score": total_score,
                "risk_level": "CRITICAL" if total_score >= 10 else "HIGH" if total_score >= 7 else "MEDIUM"
            })
        
        suspects_with_flags.sort(key=lambda x: x['total_score'], reverse=True)
        return suspects_with_flags
    
    def _layer4_patterns(self, layer3_suspects: List[Dict], evidence: List) -> List[Dict]:
        """
        Layer 4: Cross-case pattern analysis (similar MO, repeat offenders)
        """
        suspects_with_patterns = []
        all_text = " ".join([chunk.get('text', '') for _, chunk in evidence])
        
        # Extract MO characteristics from current case
        current_mo = {
            "weapon": None,
            "method": None,
            "time_of_day": None,
            "victim_type": None
        }
        
        # Weapon detection
        weapon_patterns = [
            (r"gun|firearm|shot", "firearm"),
            (r"knife|stabbed|blade", "knife"),
            (r"poison", "poison"),
            (r"blunt|bat|club", "blunt_object")
        ]
        for pat, weapon_type in weapon_patterns:
            if re.search(pat, all_text, re.I):
                current_mo["weapon"] = weapon_type
                break
        
        # Method detection
        method_patterns = [
            (r"break.in|forced.entry", "forced_entry"),
            (r"premeditated|planned", "premeditated"),
            (r"crime.of.passion|sudden", "impulsive")
        ]
        for pat, method_type in method_patterns:
            if re.search(pat, all_text, re.I):
                current_mo["method"] = method_type
                break
        
        for suspect in layer3_suspects:
            name = suspect['name']
            patterns = []
            pattern_score = 0
            
            # Check for prior offenses keywords
            prior_keywords = [
                r"previous\s+conviction",
                r"prior\s+arrest",
                r"criminal\s+record",
                r"past\s+offense",
                r"repeat\s+offender",
                r"known\s+to\s+police"
            ]
            for kw in prior_keywords:
                if re.search(f"{name}.{{0,100}}{kw}", all_text, re.I):
                    patterns.append(f"Criminal history: {kw}")
                    pattern_score += 3
            
            # Check for similar MO in evidence
            if current_mo["weapon"]:
                if re.search(f"{name}.{{0,150}}{current_mo['weapon']}", all_text, re.I):
                    patterns.append(f"Associated with {current_mo['weapon']}")
                    pattern_score += 2
            
            # Check for pattern keywords
            pattern_keywords = [
                r"similar\s+case", r"same\s+method", r"pattern\s+of", 
                r"signature", r"modus\s+operandi", r"MO"
            ]
            for kw in pattern_keywords:
                if re.search(f"{name}.{{0,150}}{kw}", all_text, re.I):
                    patterns.append(f"Pattern detected: {kw}")
                    pattern_score += 2
            
            total_score = suspect.get('total_score', 0) + pattern_score
            
            suspects_with_patterns.append({
                **suspect,
                "layer": 4,
                "patterns": patterns,
                "pattern_score": pattern_score,
                "total_score": total_score,
                "mo_match": current_mo if pattern_score > 0 else None,
                "risk_level": "CRITICAL" if total_score >= 12 else "HIGH" if total_score >= 8 else "MEDIUM"
            })
        
        suspects_with_patterns.sort(key=lambda x: x['total_score'], reverse=True)
        return suspects_with_patterns
    
    def _generate_report(self, query: str, case_info: Dict, layer1: List, 
                        layer2: List, layer3: List, layer4: List, evidence: List) -> str:
        """
        Generate comprehensive investigation report using LLM
        """
        # Build context for LLM
        context_parts = []
        
        # Add evidence chunks
        for _, chunk in evidence[:5]:
            context_parts.append(f"[Evidence] {chunk.get('text', '')}")
        
        # Build structured analysis
        analysis = f"""
INVESTIGATION ANALYSIS REQUEST

Case Query: {query}

Case Information:
- Victim: {case_info.get('victim', 'Unknown')}
- Location: {case_info.get('location', 'Unknown')}
- Time: {case_info.get('time', 'Unknown')}
- Crime Type: {case_info.get('crime_type', 'Unknown')}

LAYER 1 - PROXIMITY ANALYSIS:
Top suspects based on proximity to victim/location/time:
"""
        for i, s in enumerate(layer1[:3], 1):
            analysis += f"\n{i}. {s['name']} (Score: {s['score']}, Risk: {s['risk_level']})"
            analysis += f"\n   Evidence: {', '.join(s['evidence'][:3])}"
        
        analysis += "\n\nLAYER 2 - MOTIVE ANALYSIS:\nSuspects with identified motives:"
        for i, s in enumerate(layer2[:3], 1):
            analysis += f"\n{i}. {s['name']} (Total Score: {s['total_score']}, Risk: {s['risk_level']})"
            if s.get('motives'):
                analysis += f"\n   Motives: {', '.join(s['motives'][:3])}"
        
        analysis += "\n\nLAYER 3 - CONTRADICTION DETECTION:\nSuspects with inconsistencies:"
        for i, s in enumerate(layer3[:3], 1):
            analysis += f"\n{i}. {s['name']} (Total Score: {s['total_score']}, Risk: {s['risk_level']})"
            if s.get('contradictions'):
                analysis += f"\n   Red Flags: {', '.join(s['contradictions'][:3])}"
        
        analysis += "\n\nLAYER 4 - CROSS-CASE PATTERNS:\nSuspects with pattern matches:"
        for i, s in enumerate(layer4[:3], 1):
            analysis += f"\n{i}. {s['name']} (Final Score: {s['total_score']}, Risk: {s['risk_level']})"
            if s.get('patterns'):
                analysis += f"\n   Patterns: {', '.join(s['patterns'][:2])}"
        
        # Prepare prompt for LLM
        prompt = f"""Based on the 4-layer investigation analysis above, provide a professional investigative summary:

1. PRIMARY SUSPECT(S): Who is/are the most likely suspect(s) and why?
2. KEY EVIDENCE: What evidence is most incriminating?
3. INVESTIGATION PRIORITIES: What should investigators focus on next?
4. RISK ASSESSMENT: Immediate concerns or actions needed?

Be concise, factual, and reference specific evidence from the layers above.

{analysis}
"""
        
        # Generate using reasoner
        try:
            result = self.reasoner.generate(prompt, [(0, {"text": "\n\n".join(context_parts), "source": "investigation"})])
            return result.get('answer', analysis)
        except:
            return analysis