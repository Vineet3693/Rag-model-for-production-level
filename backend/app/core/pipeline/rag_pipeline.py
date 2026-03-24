"""
RAG Pipeline Module
Master orchestrator for the RAG system
"""
from typing import Dict, Any, List, Optional


class RAGPipeline:
    """Main RAG pipeline orchestrator"""
    
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.components = {}
    
    def initialize_components(self):
        """Initialize all pipeline components"""
        from backend.app.core.embedding.embedding_model import EmbeddingModel
        from backend.app.core.embedding.vector_store import VectorStore
        from backend.app.core.retrieval.dense_retriever import DenseRetriever
        from backend.app.core.retrieval.sparse_retriever import SparseRetriever
        from backend.app.core.retrieval.hybrid_fusion import HybridFusion
        from backend.app.core.retrieval.reranker import Reranker
        from backend.app.core.generation.groq_client import GroqClient
        from backend.app.core.generation.prompt_builder import PromptBuilder
        from backend.app.core.generation.response_formatter import ResponseFormatter
        from backend.app.core.pipeline.cache_manager import CacheManager
        
        # Initialize components
        self.embedding_model = EmbeddingModel()
        self.vector_store = VectorStore()
        self.dense_retriever = DenseRetriever(self.vector_store, self.embedding_model)
        self.sparse_retriever = SparseRetriever()
        self.hybrid_fusion = HybridFusion()
        self.reranker = Reranker()
        self.groq_client = GroqClient()
        self.prompt_builder = PromptBuilder()
        self.formatter = ResponseFormatter()
        self.cache = CacheManager()
    
    async def process_query(
        self,
        query: str,
        user_uid: str,
        top_k: int = 5,
        use_cache: bool = True
    ) -> Dict[str, Any]:
        """Process a query through the full RAG pipeline"""
        
        # Check cache
        if use_cache:
            cached = await self.cache.get(query, user_uid)
            if cached:
                return cached
        
        # Step 1: Retrieve documents (hybrid)
        dense_results = await self.dense_retriever.retrieve(query, top_k=top_k * 2)
        sparse_results = self.sparse_retriever.retrieve(query, top_k=top_k * 2)
        
        # Step 2: Fuse results
        fused_results = self.hybrid_fusion.fuse(dense_results, sparse_results, top_k=top_k)
        
        # Step 3: Rerank
        reranked = await self.reranker.rerank(query, fused_results, top_n=top_k)
        
        # Step 4: Generate answer
        prompt = self.prompt_builder.build_rag_prompt(query, reranked)
        answer = await self.groq_client.generate(prompt)
        
        # Step 5: Format response
        response = self.formatter.format_response(answer, reranked, query)
        
        # Cache result
        await self.cache.set(query, response, user_uid)
        
        return response
    
    async def ingest_document(
        self,
        content: str,
        filename: str,
        user_uid: str,
        file_type: str = "text"
    ) -> Dict[str, Any]:
        """Ingest a document into the RAG system"""
        from backend.app.core.ingestion.text_cleaner import TextCleaner
        from backend.app.core.ingestion.chunker import TextChunker
        from backend.app.core.ingestion.metadata_tagger import MetadataTagger
        
        # Clean text
        cleaner = TextCleaner()
        cleaned = cleaner.clean(content)
        
        # Chunk
        chunker = TextChunker(chunk_size=512, chunk_overlap=50)
        chunks = chunker.chunk_text(cleaned, document_id=filename, metadata={"user_uid": user_uid})
        
        # Tag metadata
        tagger = MetadataTagger()
        tagged_chunks = tagger.tag_batch(
            [c.to_dict() for c in chunks],
            user_uid=user_uid,
            document_id=filename
        )
        
        # Generate embeddings and store
        vectors = []
        for chunk in tagged_chunks:
            embedding = self.embedding_model.embed(chunk["content"])[0]
            vectors.append((chunk["chunk_id"], embedding.tolist(), chunk["metadata"]))
        
        self.vector_store.upsert_vectors(vectors, namespace=user_uid)
        
        return {"success": True, "chunks_processed": len(chunks)}
