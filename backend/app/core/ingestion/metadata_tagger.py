"""
Metadata Tagger Module
Tags document chunks with metadata including Firebase UID
"""
from typing import Dict, Any, List, Optional
from datetime import datetime
import hashlib
import uuid


class MetadataTagger:
    """
    Adds metadata tags to document chunks for better organization and retrieval
    """
    
    def __init__(
        self,
        default_tags: Optional[Dict[str, Any]] = None,
        auto_generate_ids: bool = True,
        include_timestamps: bool = True
    ):
        self.default_tags = default_tags or {}
        self.auto_generate_ids = auto_generate_ids
        self.include_timestamps = include_timestamps
    
    def tag_chunk(
        self,
        chunk_content: str,
        user_uid: str,
        document_id: str,
        chunk_id: str,
        custom_metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Tag a chunk with metadata
        """
        metadata = {
            **self.default_tags,
            "user_uid": user_uid,
            "document_id": document_id,
            "chunk_id": chunk_id,
        }
        
        # Add timestamps
        if self.include_timestamps:
            now = datetime.utcnow()
            metadata["created_at"] = now.isoformat()
            metadata["updated_at"] = now.isoformat()
        
        # Add content hash for deduplication
        metadata["content_hash"] = self._generate_content_hash(chunk_content)
        
        # Add custom metadata
        if custom_metadata:
            metadata.update(custom_metadata)
        
        return metadata
    
    def tag_document(
        self,
        document_content: str,
        user_uid: str,
        filename: str,
        file_type: str,
        custom_metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Tag an entire document with metadata
        """
        document_id = self._generate_document_id(filename, user_uid)
        
        metadata = {
            **self.default_tags,
            "user_uid": user_uid,
            "document_id": document_id,
            "filename": filename,
            "file_type": file_type,
            "file_size": len(document_content),
        }
        
        # Add timestamps
        if self.include_timestamps:
            now = datetime.utcnow()
            metadata["created_at"] = now.isoformat()
            metadata["updated_at"] = now.isoformat()
        
        # Add content hash
        metadata["content_hash"] = self._generate_content_hash(document_content)
        
        # Add custom metadata
        if custom_metadata:
            metadata.update(custom_metadata)
        
        return metadata
    
    def tag_batch(
        self,
        chunks: List[Dict[str, Any]],
        user_uid: str,
        document_id: str
    ) -> List[Dict[str, Any]]:
        """
        Tag multiple chunks at once
        """
        tagged_chunks = []
        
        for chunk in chunks:
            tagged_metadata = self.tag_chunk(
                chunk_content=chunk.get("content", ""),
                user_uid=user_uid,
                document_id=document_id,
                chunk_id=chunk.get("chunk_id", self._generate_chunk_id()),
                custom_metadata=chunk.get("metadata", {})
            )
            
            tagged_chunks.append({
                **chunk,
                "metadata": tagged_metadata
            })
        
        return tagged_chunks
    
    def _generate_content_hash(self, content: str) -> str:
        """Generate SHA256 hash of content"""
        return hashlib.sha256(content.encode('utf-8')).hexdigest()[:32]
    
    def _generate_document_id(self, filename: str, user_uid: str) -> str:
        """Generate unique document ID"""
        if self.auto_generate_ids:
            unique_string = f"{user_uid}:{filename}:{datetime.utcnow().isoformat()}"
            return hashlib.md5(unique_string.encode('utf-8')).hexdigest()
        else:
            return filename
    
    def _generate_chunk_id(self) -> str:
        """Generate unique chunk ID"""
        return str(uuid.uuid4())[:8]
    
    def add_tags(
        self,
        metadata: Dict[str, Any],
        tags: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Add additional tags to existing metadata
        """
        return {
            **metadata,
            **tags,
            "updated_at": datetime.utcnow().isoformat()
        }
    
    def extract_searchable_metadata(self, metadata: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract metadata fields that are useful for search filtering
        """
        searchable_fields = [
            "user_uid",
            "document_id",
            "filename",
            "file_type",
            "created_at",
            "tags",
            "category",
            "source",
        ]
        
        return {
            k: v for k, v in metadata.items()
            if k in searchable_fields
        }


class AdvancedMetadataTagger(MetadataTagger):
    """
    Advanced metadata tagger with automatic categorization and entity extraction
    """
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.auto_categorize = kwargs.get('auto_categorize', False)
        self.extract_entities = kwargs.get('extract_entities', False)
    
    def tag_with_nlp(
        self,
        content: str,
        user_uid: str,
        document_id: str,
        chunk_id: str
    ) -> Dict[str, Any]:
        """
        Tag chunk with NLP-derived metadata
        """
        metadata = self.tag_chunk(
            chunk_content=content,
            user_uid=user_uid,
            document_id=document_id,
            chunk_id=chunk_id
        )
        
        # Auto-categorize content
        if self.auto_categorize:
            category = self._categorize_content(content)
            metadata["category"] = category
        
        # Extract entities
        if self.extract_entities:
            entities = self._extract_entities(content)
            metadata["entities"] = entities
        
        return metadata
    
    def _categorize_content(self, content: str) -> str:
        """
        Simple keyword-based categorization
        TODO: Replace with ML-based classification
        """
        content_lower = content.lower()
        
        categories = {
            "technical": ["code", "api", "function", "class", "method", "algorithm"],
            "legal": ["contract", "agreement", "law", "regulation", "clause"],
            "financial": ["revenue", "profit", "loss", "budget", "forecast"],
            "medical": ["patient", "diagnosis", "treatment", "symptom", "medication"],
            "scientific": ["experiment", "hypothesis", "research", "study", "data"],
        }
        
        scores = {}
        for category, keywords in categories.items():
            score = sum(1 for keyword in keywords if keyword in content_lower)
            scores[category] = score
        
        if scores:
            best_category = max(scores, key=scores.get)
            if scores[best_category] > 0:
                return best_category
        
        return "general"
    
    def _extract_entities(self, content: str) -> List[str]:
        """
        Simple entity extraction
        TODO: Replace with spaCy or similar NLP library
        """
        import re
        
        # Extract potential entities (capitalized words, dates, numbers)
        patterns = [
            r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)+\b',  # Proper nouns
            r'\b\d{1,3}(,\d{3})*(?:\.\d+)?\b',       # Numbers
            r'\b\d{4}-\d{2}-\d{2}\b',                 # Dates
        ]
        
        entities = []
        for pattern in patterns:
            matches = re.findall(pattern, content)
            entities.extend(matches)
        
        return list(set(entities))[:20]  # Limit to 20 entities
