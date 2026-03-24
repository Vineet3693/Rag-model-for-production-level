"""
Prompt Builder Module
Constructs prompts for LLM generation
"""
from typing import List, Dict, Any, Optional
import os


class PromptBuilder:
    """
    Builds prompts for RAG generation
    """
    
    def __init__(self, template_path: str = None):
        self.template_path = template_path or "groq/prompts/rag_prompt.txt"
        self.system_prompt = self._load_system_prompt()
    
    def _load_system_prompt(self) -> str:
        """Load system prompt from file"""
        try:
            with open(os.path.join(self.template_path, "system_prompt.txt"), 'r') as f:
                return f.read()
        except FileNotFoundError:
            return self._default_system_prompt()
    
    def _default_system_prompt(self) -> str:
        return """You are a helpful AI assistant that answers questions based on the provided context.
Follow these guidelines:
1. Only use information from the provided context
2. If the answer is not in the context, say so clearly
3. Cite your sources when possible
4. Be concise but thorough
5. If you're unsure, express uncertainty appropriately"""
    
    def build_rag_prompt(
        self,
        query: str,
        context_chunks: List[Dict[str, Any]],
        conversation_history: Optional[List[Dict[str, str]]] = None
    ) -> str:
        """Build the main RAG prompt"""
        
        # Format context
        context_text = ""
        for i, chunk in enumerate(context_chunks, 1):
            content = chunk.get('content', '')
            source = chunk.get('metadata', {}).get('source', 'Unknown')
            context_text += f"[Source {i}: {source}]\n{content}\n\n"
        
        # Build prompt
        prompt = f"""{self.system_prompt}

CONTEXT:
{context_text}

QUESTION: {query}

ANSWER:"""
        
        return prompt
    
    def build_query_rewrite_prompt(self, query: str) -> str:
        """Build prompt for query rewriting"""
        return f"""Rewrite this query to make it more specific and searchable.
Include relevant synonyms and related concepts.

Query: {query}

Rewritten query:"""
    
    def build_hyde_prompt(self, query: str) -> str:
        """Build prompt for HyDE"""
        return f"""Given this question, write a hypothetical answer that might be found in relevant documents.
Be specific and include likely technical details.

Question: {query}

Hypothetical answer:"""
    
    def build_evaluation_prompt(
        self,
        query: str,
        answer: str,
        contexts: List[str]
    ) -> str:
        """Build prompt for answer evaluation"""
        contexts_text = "\n\n".join([f"Context {i+1}: {c}" for i, c in enumerate(contexts)])
        
        return f"""Evaluate the following answer based on the provided contexts.

QUERY: {query}

{contexts_text}

ANSWER: {answer}

Evaluation:"""
