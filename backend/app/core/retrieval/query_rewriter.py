"""
Query Rewriter Module
Implements HyDE and multi-query rewriting for better retrieval
"""
from typing import List, Dict, Any, Optional
import os


class QueryRewriter:
    """
    Rewrites queries to improve retrieval performance
    """
    
    def __init__(self, groq_client=None):
        self.groq_client = groq_client
        self.model_name = os.getenv("GROQ_FAST_MODEL", "llama3-8b-8192")
    
    async def rewrite_query(
        self,
        query: str,
        num_variations: int = 3
    ) -> List[str]:
        """
        Generate multiple query variations using LLM
        """
        prompt = f"""Given this query, generate {num_variations} different ways to ask the same question.
Keep each variation concise and focused on the key information needs.

Original query: {query}

Generate {num_variations} variations (one per line):"""

        try:
            if self.groq_client:
                response = await self.groq_client.generate(
                    prompt=prompt,
                    model=self.model_name,
                    max_tokens=500,
                    temperature=0.7
                )
                
                variations = [
                    v.strip() for v in response.split('\n') 
                    if v.strip() and len(v.strip()) > 5
                ]
                return variations[:num_variations]
        except Exception as e:
            print(f"Error rewriting query: {e}")
        
        # Fallback: return original query
        return [query]
    
    async def hyde(
        self,
        query: str,
        max_tokens: int = 200
    ) -> str:
        """
        Hypothetical Document Embedding (HyDE)
        Generate a hypothetical answer to use for retrieval
        """
        prompt = f"""Given this question, write a hypothetical answer that might be found in relevant documents.
Be specific and include likely technical details.

Question: {query}

Hypothetical answer:"""

        try:
            if self.groq_client:
                response = await self.groq_client.generate(
                    prompt=prompt,
                    model=self.model_name,
                    max_tokens=max_tokens,
                    temperature=0.3
                )
                return response.strip()
        except Exception as e:
            print(f"Error generating HyDE: {e}")
        
        # Fallback: return original query
        return query
    
    async def expand_query(
        self,
        query: str,
        context: Optional[str] = None
    ) -> str:
        """
        Expand query with additional context and clarifications
        """
        prompt = f"""Expand this query to make it more specific and searchable.
Include relevant synonyms and related concepts.

Query: {query}
{"Context: " + context if context else ""}

Expanded query:"""

        try:
            if self.groq_client:
                response = await self.groq_client.generate(
                    prompt=prompt,
                    model=self.model_name,
                    max_tokens=300,
                    temperature=0.2
                )
                return response.strip()
        except Exception as e:
            print(f"Error expanding query: {e}")
        
        return query
    
    async def decompose_query(
        self,
        query: str,
        num_subqueries: int = 2
    ) -> List[str]:
        """
        Decompose complex query into simpler sub-queries
        """
        prompt = f"""Break down this complex query into {num_subqueries} simpler sub-questions.
Each sub-question should focus on one aspect of the original query.

Query: {query}

Sub-questions:"""

        try:
            if self.groq_client:
                response = await self.groq_client.generate(
                    prompt=prompt,
                    model=self.model_name,
                    max_tokens=400,
                    temperature=0.3
                )
                
                subqueries = [
                    q.strip() for q in response.split('\n')
                    if q.strip() and '?' in q
                ]
                return subqueries[:num_subqueries] if subqueries else [query]
        except Exception as e:
            print(f"Error decomposing query: {e}")
        
        return [query]


class MultiQueryRetriever:
    """
    Combines multiple query rewriting strategies
    """
    
    def __init__(self, rewriter: QueryRewriter):
        self.rewriter = rewriter
    
    async def retrieve_queries(
        self,
        original_query: str,
        strategies: List[str] = ["variations", "hyde"]
    ) -> Dict[str, Any]:
        """
        Apply multiple query rewriting strategies
        """
        results = {
            "original": original_query,
            "variations": [],
            "hyde": None,
            "expanded": None,
            "subqueries": []
        }
        
        if "variations" in strategies:
            results["variations"] = await self.rewriter.rewrite_query(original_query)
        
        if "hyde" in strategies:
            results["hyde"] = await self.rewriter.hyde(original_query)
        
        if "expanded" in strategies:
            results["expanded"] = await self.rewriter.expand_query(original_query)
        
        if "decompose" in strategies:
            results["subqueries"] = await self.rewriter.decompose_query(original_query)
        
        return results
    
    def get_all_queries(self, results: Dict[str, Any]) -> List[str]:
        """
        Extract all unique queries from results
        """
        queries = {results["original"]}
        
        queries.update(results.get("variations", []))
        
        if results.get("hyde"):
            queries.add(results["hyde"])
        
        if results.get("expanded"):
            queries.add(results["expanded"])
        
        queries.update(results.get("subqueries", []))
        
        return list(queries)
