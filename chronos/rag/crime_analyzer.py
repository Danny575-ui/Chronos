"""
Professional Crime Analysis Engine
Based on forensic science and investigative psychology
"""
from typing import Dict, List, Any
import re


class CrimeAnalyzer:
    """
    Professional crime analysis system using:
    - Crime scene analysis
    - Victimology
    - Behavioral profiling
    - Case linkage
    - Geographic profiling
    - Forensic intelligence
    """
    
    def __init__(self, retriever, reasoner):
        self.retriever = retriever
        self.reasoner = reasoner
        self.all_cases = []  # Store all case data for cross-case analysis
    
    def analyze(self, query: str) -> str:
        """
        Main analysis function - routes to appropriate analysis type
        """
        query_lower = query.lower()
        
        # Retrieve relevant evidence from all cases
        evidence = self.retriever.retrieve(query, k=15)
        
        # Store case IDs for cross-case analysis
        case_ids = list(set([chunk.get('doc_id', 'unknown') for _, chunk in evidence]))
        
        # Determine analysis type based on query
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
            # General investigation query
            return self._general_analysis(query, evidence, case_ids)
    
    def _analyze_suspects(self, query: str, evidence: List, case_ids: List) -> str:
        """Identify and analyze potential suspects"""
        
        # Build comprehensive context
        context = self._build_context(evidence)
        
        # Create structured prompt following professional methodology
        prompt = f"""CRIME SCENE & EVIDENCE ANALYSIS (Step 1):

Evidence from case files:
{context}

Cases involved: {', '.join(case_ids)}

SUSPECT IDENTIFICATION PROTOCOL:

1. CRIME SCENE ANALYSIS:
   - What physical evidence links specific individuals?
   - DNA, fingerprints, digital traces, witnesses?

2. BEHAVIORAL PROFILING (Investigative Psychology):
   - Analyze offender behavior at scene
   - Level of violence/control shown
   - Planning vs impulsive indicators
   - Interpersonal coherence (behavior reflects personality)

3. VICTIMOLOGY:
   - Why was this victim targeted?
   - Relationship to suspects?
   - Random vs targeted attack?

4. GEOGRAPHIC PROFILING:
   - Who had access/proximity to crime scene?
   - Travel patterns and anchor points?

5. CROSS-CASE LINKAGE:
   - Similar MO in other cases?
   - Signature behaviors matching?

6. FORENSIC INTELLIGENCE:
   - DNA matches across cases?
   - Digital footprints?
   - Evidence correlation?

Provide professional investigative analysis identifying:
- PRIMARY SUSPECTS (with evidence)
- PERSONS OF INTEREST
- BEHAVIORAL PROFILE of likely offender
- ACTIONABLE RECOMMENDATIONS for investigators

Be specific. Cite evidence. Use investigative terminology."""

        result = self.reasoner.generate(prompt, [(0, {"text": context, "source": "crime_analysis"})])
        answer = result.get('answer', '')
        
        # Add cross-case insights
        if len(case_ids) > 1:
            answer += f"\n\n🔗 **CROSS-CASE ANALYSIS:**\nMultiple cases detected ({', '.join(case_ids)}). "
            answer += self._find_cross_case_patterns(evidence, case_ids)
        
        return answer
    
    def _analyze_victim(self, query: str, evidence: List) -> str:
        """Victimology assessment"""
        
        context = self._build_context(evidence)
        
        prompt = f"""VICTIMOLOGY ASSESSMENT (Step 2):

Case evidence:
{context}

VICTIMOLOGY PROTOCOL:

1. VICTIM BACKGROUND:
   - Who was the victim?
   - Age, occupation, lifestyle, routines?

2. RISK ASSESSMENT:
   - High-risk lifestyle (e.g., risky behaviors)?
   - Low-risk (targeted specifically)?
   - Lifestyle exposure to offenders?

3. TARGETING ANALYSIS:
   - Why THIS victim specifically?
   - Opportunistic (wrong place/time)?
   - Deliberate (stalked/planned)?
   - Symbolic significance?

4. RELATIONSHIPS:
   - Known enemies/conflicts?
   - Financial disputes?
   - Romantic/domestic issues?

5. LAST KNOWN MOVEMENTS:
   - Where was victim before incident?
   - Who saw victim last?
   - Deviation from routine?

Provide detailed victimology assessment explaining:
- Why victim was targeted
- Risk factors
- Relationship to offender (stranger vs known)
- Investigative significance"""

        result = self.reasoner.generate(prompt, [(0, {"text": context, "source": "victimology"})])
        return result.get('answer', '')
    
    def _analyze_motive(self, query: str, evidence: List) -> str:
        """Motive analysis"""
        
        context = self._build_context(evidence)
        
        prompt = f"""MOTIVE ANALYSIS:

Case evidence:
{context}

MOTIVE CATEGORIES TO ANALYZE:

1. FINANCIAL:
   - Money, debt, inheritance, insurance?
   - Robbery, extortion, fraud?

2. PERSONAL/EMOTIONAL:
   - Revenge, jealousy, hatred?
   - Domestic violence, crimes of passion?
   - Rejection, humiliation?

3. POWER/CONTROL:
   - Dominance, sadistic pleasure?
   - Sexual motivation?

4. ELIMINATION:
   - Silencing witness?
   - Removing obstacle/rival?

5. IDEOLOGICAL:
   - Hate crime, extremism?
   - Gang-related?

6. PSYCHOLOGICAL:
   - Mental illness, compulsion?
   - Thrill-seeking?

Analyze the evidence and identify:
- PRIMARY MOTIVE (with supporting evidence)
- SECONDARY MOTIVES
- Behavioral indicators supporting motive
- How motive affects suspect profile"""

        result = self.reasoner.generate(prompt, [(0, {"text": context, "source": "motive_analysis"})])
        return result.get('answer', '')
    
    def _analyze_evidence(self, query: str, evidence: List) -> str:
        """Forensic evidence analysis"""
        
        context = self._build_context(evidence)
        
        prompt = f"""FORENSIC EVIDENCE ANALYSIS:

Available evidence:
{context}

EVIDENCE EVALUATION PROTOCOL:

1. BIOLOGICAL EVIDENCE:
   - DNA present? Matches in database?
   - Blood spatter pattern analysis?
   - Hair, fibers, bodily fluids?

2. TRACE EVIDENCE:
   - Fingerprints? Quality and location?
   - Shoe prints, tire tracks?
   - Tool marks, ballistics?

3. DIGITAL EVIDENCE:
   - Phone records, GPS data?
   - CCTV footage quality and coverage?
   - Social media, email trails?

4. PHYSICAL EVIDENCE:
   - Weapons recovered?
   - Documents, photos?
   - Stolen property?

5. WITNESS TESTIMONY:
   - Credibility assessment?
   - Corroboration across witnesses?
   - Contradictions?

6. EVIDENCE QUALITY:
   - Strong (direct) vs weak (circumstantial)?
   - Chain of custody issues?
   - Gaps in evidence?

Provide analysis of:
- STRONGEST EVIDENCE pointing to suspect
- Evidence gaps needing attention
- Forensic intelligence opportunities
- Evidence reliability assessment"""

        result = self.reasoner.generate(prompt, [(0, {"text": context, "source": "forensic_analysis"})])
        return result.get('answer', '')
    
    def _link_cases(self, query: str, evidence: List, case_ids: List) -> str:
        """Case linkage analysis"""
        
        context = self._build_context(evidence)
        
        prompt = f"""CASE LINKAGE ANALYSIS:

Evidence from {len(case_ids)} cases: {', '.join(case_ids)}

{context}

BEHAVIORAL LINKAGE PROTOCOL:

1. MODUS OPERANDI (MO):
   - How crimes were committed (method)?
   - Similar entry/exit points?
   - Similar weapons/tools?
   - Time of day patterns?
   - Victim selection similarities?

2. SIGNATURE BEHAVIORS:
   - Unique ritualistic elements?
   - Unnecessary actions (psychological need)?
   - Trophies taken?
   - Staging/posing?
   - Messages left?

3. GEOGRAPHIC PATTERN:
   - Crime locations relationship?
   - Distance between incidents?
   - Possible anchor point (offender's base)?

4. TEMPORAL PATTERN:
   - Cooling-off period consistency?
   - Day/time patterns?
   - Escalation over time?

5. FORENSIC LINKAGE:
   - DNA matches across cases?
   - Same weapon/tool?
   - Similar trace evidence?

Analyze and provide:
- Are these cases LINKED? (Yes/No with confidence)
- Behavioral similarities (MO + signature)
- Differences (offender evolution vs different offender)
- Geographic/temporal patterns
- Likelihood of serial offender"""

        result = self.reasoner.generate(prompt, [(0, {"text": context, "source": "case_linkage"})])
        return result.get('answer', '')
    
    def _provide_suggestions(self, query: str, evidence: List, case_ids: List) -> str:
        """Provide investigative suggestions when case is stuck"""
        
        context = self._build_context(evidence)
        
        prompt = f"""INVESTIGATIVE STRATEGY CONSULTATION:

Current case status:
{context}

Cases: {', '.join(case_ids)}

WHEN INVESTIGATION IS STUCK - RECOMMENDATIONS:

1. RE-EXAMINE EVIDENCE:
   - Review CCTV footage again (different analyst?)
   - Re-test biological evidence with new tech?
   - Digital forensics - recover deleted data?
   - Check evidence for missed trace materials?

2. EXPAND INVESTIGATION:
   - Canvass wider area for witnesses?
   - Check similar unsolved cases (linkage)?
   - Financial records deep-dive?
   - Social media/digital footprint analysis?

3. INTERVIEW STRATEGIES:
   - Re-interview key witnesses (cognitive interview)?
   - Interview suspects again (Reid technique)?
   - Identify new persons of interest?

4. FORENSIC RE-ANALYSIS:
   - Submit DNA to genealogy databases?
   - Advanced fingerprint enhancement?
   - 3D crime scene reconstruction?
   - Forensic anthropology/entomology?

5. GEOGRAPHIC/BEHAVIORAL:
   - Geographic profiling for anchor point?
   - Behavioral analysis review (expert consult)?
   - Victimology re-assessment?

6. TECHNOLOGY/DATABASES:
   - Check national/international databases?
   - License plate readers, phone tower dumps?
   - Facial recognition on crowds/CCTV?

7. COLD CASE TECHNIQUES:
   - Fresh eyes - new investigator review?
   - Media appeal for new witnesses?
   - Reward offering?

Analyze the current case and provide:
- SPECIFIC NEXT STEPS (prioritized)
- Evidence gaps to address
- New investigative avenues
- Technical resources to deploy
- Interview targets and strategies"""

        result = self.reasoner.generate(prompt, [(0, {"text": context, "source": "investigation_strategy"})])
        
        # Add automated suggestions based on patterns
        answer = result.get('answer', '')
        answer += "\n\n📋 **AUTOMATED RECOMMENDATIONS:**\n"
        answer += self._generate_automated_suggestions(evidence, context)
        
        return answer
    
    def _general_analysis(self, query: str, evidence: List, case_ids: List) -> str:
        """General investigative query"""
        
        context = self._build_context(evidence)
        
        prompt = f"""CRIMINAL INVESTIGATION ANALYSIS:

Query: {query}

Evidence from cases ({', '.join(case_ids)}):
{context}

Provide professional investigative analysis addressing the query.

Use this framework:
1. What does the evidence show?
2. Who are potential suspects/persons of interest?
3. What are the motives?
4. What evidence is strongest?
5. What should investigators focus on next?
6. Are there links to other cases?

Be specific, cite evidence, provide actionable insights."""

        result = self.reasoner.generate(prompt, [(0, {"text": context, "source": "general_investigation"})])
        return result.get('answer', '')
    
    def _build_context(self, evidence: List) -> str:
        """Build comprehensive context from evidence chunks"""
        context_parts = []
        for i, (score, chunk) in enumerate(evidence[:10], 1):
            source = chunk.get('source', chunk.get('doc_id', 'unknown'))
            text = chunk.get('text', '')
            context_parts.append(f"[Evidence {i} - {source}]\n{text}\n")
        
        return "\n---\n".join(context_parts)
    
    def _find_cross_case_patterns(self, evidence: List, case_ids: List) -> str:
        """Find patterns across multiple cases"""
        
        # Group evidence by case
        cases = {}
        for _, chunk in evidence:
            case_id = chunk.get('doc_id', 'unknown')
            if case_id not in cases:
                cases[case_id] = []
            cases[case_id].append(chunk.get('text', ''))
        
        patterns = []
        
        # Check for common MO elements
        all_text = " ".join([" ".join(texts) for texts in cases.values()])
        
        # Weapon similarities
        weapons = re.findall(r'\b(knife|gun|firearm|poison|strangulation|blunt\s+object)\b', all_text, re.I)
        if len(set(weapons)) == 1 and len(weapons) > 1:
            patterns.append(f"Same weapon type across cases: {weapons[0]}")
        
        # Time patterns
        times = re.findall(r'\b(\d{1,2}:\d{2}\s*(?:AM|PM)?)\b', all_text, re.I)
        if len(times) > 1:
            patterns.append(f"Multiple incidents at similar times")
        
        # Location patterns
        locations = re.findall(r'\b(street|park|home|building|alley)\b', all_text, re.I)
        if locations:
            patterns.append(f"Location pattern: {', '.join(set(locations))}")
        
        if patterns:
            return "Possible linkage indicators: " + "; ".join(patterns)
        else:
            return "No obvious behavioral linkage detected. Cases may be unrelated or offender varies MO."
    
    def _generate_automated_suggestions(self, evidence: List, context: str) -> str:
        """Generate automated investigative suggestions based on patterns"""
        suggestions = []
        
        # Check for CCTV mentions
        if re.search(r'\bCCTV\b|\bfootage\b|\bsurveillance\b', context, re.I):
            if re.search(r'\b(unclear|poor\s+quality|grainy|masked)\b', context, re.I):
                suggestions.append("🎥 CCTV footage quality issues detected - Consider: Video enhancement software, consult forensic video analyst, check for additional camera angles")
        
        # Check for DNA evidence
        if re.search(r'\bDNA\b', context, re.I):
            if not re.search(r'\bmatch\b|\bidentified\b', context, re.I):
                suggestions.append("🧬 DNA present but no match - Consider: Genealogy database search, expand DNA database checks, re-test with new technology")
        
        # Check for witness issues
        if re.search(r'\bwitness\b', context, re.I):
            if re.search(r'\bcontradict\b|\bconflict\b|\binconsistent\b', context, re.I):
                suggestions.append("👁️ Witness contradictions detected - Consider: Cognitive interviews, polygraph tests, timeline reconstruction")
        
        # Check for digital evidence
        if re.search(r'\bphone\b|\bcell\b|\bdigital\b', context, re.I):
            suggestions.append("📱 Digital evidence present - Consider: Tower dump analysis, deleted data recovery, social media deep dive")
        
        # Check for financial aspects
        if re.search(r'\bmoney\b|\bdebt\b|\binherit\b|\binsurance\b', context, re.I):
            suggestions.append("💰 Financial motive indicators - Consider: Bank records subpoena, asset investigation, insurance policy review")
        
        if not suggestions:
            suggestions.append("✓ Evidence appears comprehensive - Focus on suspect interviews and forensic analysis")
        
        return "\n".join([f"  • {s}" for s in suggestions])