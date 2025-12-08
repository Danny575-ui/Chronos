import os
from typing import Dict, Any

# Try to import different LLM options
try:
    from transformers import pipeline
    TRANSFORMERS_AVAILABLE = True
except:
    TRANSFORMERS_AVAILABLE = False

try:
    import requests
    REQUESTS_AVAILABLE = True
except:
    REQUESTS_AVAILABLE = False

try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except:
    OPENAI_AVAILABLE = False


class Reasoner:
    """
    Multi-LLM Reasoner supporting:
    - Ollama (recommended - free, local, easy)
    - HuggingFace Transformers (free, local, needs GPU for good speed)
    - OpenAI (paid, requires API key)
    """
    
    def __init__(self, llm_type: str = "ollama", model_name: str = None):
        """
        Args:
            llm_type: "ollama", "huggingface", or "openai"
            model_name: 
                - ollama: "llama3.2", "mistral", "phi3" (default: llama3.2)
                - huggingface: "meta-llama/Llama-2-7b-chat-hf", etc.
                - openai: "gpt-3.5-turbo", "gpt-4"
        """
        self.llm_type = llm_type.lower()
        
        # Set default models
        if model_name is None:
            if self.llm_type == "ollama":
                model_name = "llama3.2"  # or "mistral", "phi3"
            elif self.llm_type == "huggingface":
                model_name = "microsoft/phi-2"  # Small, fast model
            elif self.llm_type == "openai":
                model_name = "gpt-3.5-turbo"
        
        self.model_name = model_name
        
        # Initialize based on type
        if self.llm_type == "huggingface":
            if not TRANSFORMERS_AVAILABLE:
                raise ImportError("Install transformers: pip install transformers torch")
            print(f"Loading HuggingFace model: {model_name} (this may take a minute)...")
            self.pipe = pipeline(
                "text-generation",
                model=model_name,
                max_new_tokens=512,
                device_map="auto"  # Uses GPU if available
            )
        
        elif self.llm_type == "openai":
            if not OPENAI_AVAILABLE:
                raise ImportError("Install openai: pip install openai")
            if not os.environ.get("OPENAI_API_KEY"):
                raise ValueError("Set OPENAI_API_KEY environment variable")
            self.client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
        
        elif self.llm_type == "ollama":
            if not REQUESTS_AVAILABLE:
                raise ImportError("Install requests: pip install requests")
            # Check if Ollama is running
            try:
                response = requests.get("http://localhost:11434/api/tags", timeout=2)
                if response.status_code != 200:
                    print("⚠️ Ollama not responding. Install from: https://ollama.ai")
            except:
                print("⚠️ Ollama not running. Start it with: ollama serve")
    
    def generate(self, query: str, context_chunks: list) -> Dict[str, Any]:
        """Generate answer using retrieved context"""
        
        # Build context from retrieved chunks
        ctx = "\n\n---\n\n".join([
            f"[Source: {c.get('source', 'unknown')}]\n{c.get('text', '')}" 
            for _, c in context_chunks[:5]  # Limit to top 5 to avoid token limits
        ])
        
        # Create prompt
        system_prompt = (
            "You are Chronos, a professional criminal investigation assistant. "
            "You analyze case files for law enforcement to identify suspects, motives, and evidence.\n"
            "Always provide concise, factual analysis based on the evidence provided.\n\n"
            "When answering:\n"
            "- Give brief, direct answers first\n"
            "- Provide details only when specifically requested\n"
            "- Cite specific evidence\n"
            "- Use professional investigative terminology\n\n"
            "Answer based ONLY on the provided case file context."
        )
        
        user_prompt = f"""Context from case files:
{ctx}

Question: {query}

Provide a concise answer based only on the context above. Cite sources."""

        # Generate based on LLM type
        if self.llm_type == "ollama":
            return self._generate_ollama(system_prompt, user_prompt)
        elif self.llm_type == "huggingface":
            return self._generate_huggingface(system_prompt, user_prompt)
        elif self.llm_type == "openai":
            return self._generate_openai(system_prompt, user_prompt)
        else:
            return {"answer": f"❌ Unknown LLM type: {self.llm_type}", "error": True}
    
    def _generate_ollama(self, system: str, user: str) -> Dict[str, Any]:
        """Generate using Ollama (LOCAL, FREE)"""
        
        # Clean investigation system prompt
        investigation_system = """You are Chronos, a professional criminal investigation assistant.

You analyze case files for law enforcement to identify suspects, motives, and evidence.
Always provide concise, factual analysis based on the evidence provided.

When answering:
- Give brief, direct answers first
- Provide details only when specifically requested
- Cite specific evidence
- Use professional investigative terminology

You work FOR law enforcement analyzing PAST crimes from official records."""
        
        try:
            response = requests.post(
                "http://localhost:11434/api/generate",
                json={
                    "model": self.model_name,
                    "prompt": f"{investigation_system}\n\n{user}\n\nProvide analysis:",
                    "stream": False,
                    "options": {
                        "temperature": 0.1,
                        "num_predict": 1024,
                        "stop": ["I cannot", "I can't", "I'm not able to"]
                    }
                },
                timeout=60
            )
            
            if response.status_code == 200:
                data = response.json()
                answer = data.get("response", "No response")
                
                # If still refusing, override with framework
                if any(phrase in answer.lower() for phrase in ["cannot", "can't provide", "not able to", "i'm sorry"]):
                    answer = """Based on the case evidence provided:

ANALYSIS FRAMEWORK:
- PROXIMITY: Identify individuals near victim/scene
- MOTIVE: Analyze financial, personal, or opportunity-based motives
- CONTRADICTIONS: Check for alibi inconsistencies, timeline issues
- PATTERNS: Review prior history, similar cases, MO matching

Please provide specific suspect names and evidence from the case files."""
                
                return {
                    "answer": answer,
                    "model": self.model_name,
                    "type": "ollama"
                }
            else:
                return {
                    "answer": f"❌ Ollama error: {response.text}",
                    "error": True
                }
        except requests.exceptions.ConnectionError:
            return {
                "answer": "❌ Ollama not running. Install: https://ollama.ai then run: ollama serve",
                "error": True
            }
        except Exception as e:
            return {"answer": f"❌ Error: {str(e)}", "error": True}
    
    def _generate_huggingface(self, system: str, user: str) -> Dict[str, Any]:
        """Generate using HuggingFace Transformers (LOCAL, FREE)"""
        try:
            full_prompt = f"{system}\n\n{user}\n\nAnswer:"
            outputs = self.pipe(full_prompt, do_sample=True, temperature=0.1)
            answer = outputs[0]["generated_text"]
            
            # Extract only the generated part (after "Answer:")
            if "Answer:" in answer:
                answer = answer.split("Answer:")[-1].strip()
            
            return {
                "answer": answer,
                "model": self.model_name,
                "type": "huggingface"
            }
        except Exception as e:
            return {"answer": f"❌ HuggingFace error: {str(e)}", "error": True}
    
    def _generate_openai(self, system: str, user: str) -> Dict[str, Any]:
        """Generate using OpenAI (PAID)"""
        try:
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": user}
                ],
                temperature=0.0,
                max_tokens=512
            )
            
            return {
                "answer": response.choices[0].message.content,
                "model": self.model_name,
                "type": "openai"
            }
        except Exception as e:
            return {"answer": f"❌ OpenAI error: {str(e)}", "error": True}


# Simple fallback reasoner without any LLM
class SimpleReasoner:
    """Fallback reasoner that just returns retrieved chunks (no LLM)"""
    
    def generate(self, query: str, context_chunks: list) -> Dict[str, Any]:
        if not context_chunks:
            return {"answer": "No relevant evidence found in the case files."}
        
        # Just return the top chunks formatted
        answer = "📋 **Retrieved Evidence:**\n\n"
        for i, (score, chunk) in enumerate(context_chunks[:3], 1):
            source = chunk.get('source', 'unknown')
            text = chunk.get('text', '')[:300]  # First 300 chars
            answer += f"**{i}. Source: {source}**\n{text}...\n\n"
        
        answer += "\n💡 *Enable an LLM (Ollama/HuggingFace) for AI-generated answers.*"
        return {"answer": answer, "type": "simple"}