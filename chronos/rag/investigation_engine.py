"""
Professional Crime Analysis Engine - Simplified for brief answers
"""
from typing import Dict, List, Any
import re


class CrimeAnalyzer:
    """Professional crime analysis system with brief/detailed answer modes"""
    
    def __init__(self, retriever, reasoner):
        self.retriever = retriever
        self.reasoner = reasoner
    
    def analyze(self, query: str) -> str:
        """Main analysis function"""
        query_lower = query.lower()
        evidence = self.retriever.retrieve(query, k=15)
        case_ids = list(set([chunk.get('doc_id', 'unknown') for _, chunk in evidence]))
        
        # Route to appropriate analysis
        if any(word in query_lower for word in ['suspect', 'who did', 'perpetrator', 'offender']):
            return self._analyze_suspects(query, evidence, case_ids)
        elif any(word in query_lower for word in ['victim', 'target']):
            return self._analyze_victim(query, evidence)
        elif any(word in query_lower for word in ['motive', 'why', 'reason']):
            return self._analyze_motive(query, evidence)
        elif any(word in query_lower for word in ['evidence', 'proof', 'forensic']):
            return self._analyze_evidence(query, evidence)
        elif any(word in query_lower for word in ['link', 'similar', 'connection', 'pattern']):
            return self._link_cases(query, evidence, case_ids)
        elif any(word in query_lower for word in ['stuck', 'help', 'suggest', 'recommend', 'next']):
            return self._provide_suggestions(query, evidence, case_ids)
        else:
            return self._general_analysis(query, evidence, case_ids)
    
    def _analyze_suspects(self, query: str, evidence: List, case_ids: List) -> str:
        """Identify suspects - brief or detailed based on query"""
        context = self._build_context(evidence)
        wants_brief = not any(word in query.lower() for word in ['explain', 'detail', 'why', 'how', 'full', 'elaborate'])
        
        if wants_brief:
            prompt = f"""Based on this evidence, who is the primary suspect? Answer in 1-2 sentences.

Evidence: {context}

Format: "[Name] is the primary suspect because [main reason]."
Be specific and concise."""
        else:
            prompt = f"""Analyze suspects based on evidence.

Evidence: {context}

1. Primary suspect (with evidence)?
2. Physical evidence linking them?
3. Behavioral indicators?
4. Next investigative steps?

Be specific but concise."""
        
        result = self.reasoner.generate(prompt, [(0, {"text": context, "source": "suspects"})])
        answer = result.get('answer', '')
        
        if not wants_brief and len(case_ids) > 1:
            answer += f"\n\n🔗 {self._find_cross_case_patterns(evidence, case_ids)}"
        
        return answer
    
    def _analyze_victim(self, query: str, evidence: List) -> str:
        """Victimology"""
        context = self._build_context(evidence)
        wants_brief = not any(word in query.lower() for word in ['explain', 'detail', 'why', 'elaborate'])
        
        if wants_brief:
            prompt = f"""Who was the victim and why targeted? 1-2 sentences.
Evidence: {context}"""
        else:
            prompt = f"""Victim analysis:
Evidence: {context}

1. Who was victim?
2. Why targeted?
3. Risk factors?"""
        
        result = self.reasoner.generate(prompt, [(0, {"text": context, "source": "victim"})])
        return result.get('answer', '')
    
    def _analyze_motive(self, query: str, evidence: List) -> str:
        """Motive analysis"""
        context = self._build_context(evidence)
        wants_brief = not any(word in query.lower() for word in ['explain', 'detail', 'why', 'elaborate'])
        
        if wants_brief:
            prompt = f"""What is the motive? 1-2 sentences.
Evidence: {context}"""
        else:
            prompt = f"""Motive analysis:
Evidence: {context}

1. Primary motive?
2. Evidence supporting it?"""
        
        result = self.reasoner.generate(prompt, [(0, {"text": context, "source": "motive"})])
        return result.get('answer', '')
    
    def _analyze_evidence(self, query: str, evidence: List) -> str:
        """Evidence analysis"""
        context = self._build_context(evidence)
        wants_brief = not any(word in query.lower() for word in ['explain', 'detail', 'elaborate'])
        
        if wants_brief:
            prompt = f"""What is the strongest evidence? 1-2 sentences.
Evidence: {context}"""
        else:
            prompt = f"""Evidence analysis:
{context}

1. Strongest evidence?
2. DNA/fingerprints?
3. Gaps?"""
        
        result = self.reasoner.generate(prompt, [(0, {"text": context, "source": "evidence"})])
        return result.get('answer', '')
    
    def _link_cases(self, query: str, evidence: List, case_ids: List) -> str:
        """Case linkage"""
        context = self._build_context(evidence)
        
        prompt = f"""Are these cases linked?

Evidence from {len(case_ids)} cases: {', '.join(case_ids)}
{context}

Analyze: Similar MO? Same offender? Be concise."""
        
        result = self.reasoner.generate(prompt, [(0, {"text": context, "source": "linkage"})])
        return result.get('answer', '')
    
    def _provide_suggestions(self, query: str, evidence: List, case_ids: List) -> str:
        """Investigative suggestions"""
        context = self._build_context(evidence)
        
        prompt = f"""Investigation stuck. What should investigators do next?

Evidence: {context}

Provide 3-5 specific recommendations."""
        
        result = self.reasoner.generate(prompt, [(0, {"text": context, "source": "suggestions"})])
        answer = result.get('answer', '')
        answer += "\n\n📋 " + self._generate_automated_suggestions(evidence, context)
        return answer
    
    def _general_analysis(self, query: str, evidence: List, case_ids: List) -> str:
        """General query"""
        context = self._build_context(evidence)
        
        prompt = f"""Answer: {query}

Evidence: {context}

Be clear and concise."""
        
        result = self.reasoner.generate(prompt, [(0, {"text": context, "source": "general"})])
        return result.get('answer', '')
    
    def _build_context(self, evidence: List) -> str:
        """Build context from evidence"""
        context_parts = []
        for i, (score, chunk) in enumerate(evidence[:8], 1):  # Reduced from 10 to 8
            source = chunk.get('source', chunk.get('doc_id', 'unknown'))
            text = chunk.get('text', '')
            context_parts.append(f"[{source}] {text}")
        return "\n---\n".join(context_parts)
    
    def _find_cross_case_patterns(self, evidence: List, case_ids: List) -> str:
        """Find cross-case patterns"""
        cases = {}
        for _, chunk in evidence:
            case_id = chunk.get('doc_id', 'unknown')
            if case_id not in cases:
                cases[case_id] = []
            cases[case_id].append(chunk.get('text', ''))
        
        all_text = " ".join([" ".join(texts) for texts in cases.values()])
        patterns = []
        
        weapons = re.findall(r'\b(knife|gun|firearm|poison)\b', all_text, re.I)
        if len(set(weapons)) == 1 and len(weapons) > 1:
            patterns.append(f"Same weapon: {weapons[0]}")
        
        times = re.findall(r'\b(\d{1,2}:\d{2}\s*(?:AM|PM)?)\b', all_text, re.I)
        if len(times) > 1:
            patterns.append("Similar time patterns")
        
        return "Cross-case: " + "; ".join(patterns) if patterns else "No obvious cross-case linkage"
    
    def _generate_automated_suggestions(self, evidence: List, context: str) -> str:
        """Generate suggestions"""
        suggestions = []
        
        if re.search(r'\bCCTV\b|\bfootage\b', context, re.I):
            if re.search(r'\b(unclear|poor|grainy)\b', context, re.I):
                suggestions.append("🎥 Enhance CCTV footage")
        
        if re.search(r'\bDNA\b', context, re.I):
            if not re.search(r'\bmatch\b', context, re.I):
                suggestions.append("🧬 Expand DNA database search")
        
        if re.search(r'\bwitness\b', context, re.I):
            if re.search(r'\bcontradict\b', context, re.I):
                suggestions.append("👁️ Re-interview witnesses")
        
        return "\n".join([f"  • {s}" for s in suggestions]) if suggestions else "  • Focus on suspect interviews"