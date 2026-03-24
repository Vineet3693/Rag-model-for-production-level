"""
Text Chunking Module
Splits documents into chunks for embedding and retrieval
"""
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass


@dataclass
class Chunk:
    """Represents a text chunk with metadata"""
    content: str
    chunk_id: str
    document_id: str
    start_index: int
    end_index: int
    metadata: Dict[str, Any]
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "content": self.content,
            "chunk_id": self.chunk_id,
            "document_id": self.document_id,
            "start_index": self.start_index,
            "end_index": self.end_index,
            "metadata": self.metadata
        }


class TextChunker:
    """
    Splits text into chunks using various strategies
    """
    
    def __init__(
        self,
        chunk_size: int = 512,
        chunk_overlap: int = 50,
        min_chunk_size: int = 50,
        separator: str = "\n",
        length_function: callable = None
    ):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.min_chunk_size = min_chunk_size
        self.separator = separator
        self.length_function = length_function or len
    
    def chunk_text(
        self,
        text: str,
        document_id: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> List[Chunk]:
        """
        Split text into overlapping chunks
        """
        if not text:
            return []
        
        metadata = metadata or {}
        chunks = []
        start_index = 0
        text_length = len(text)
        chunk_counter = 0
        
        while start_index < text_length:
            # Calculate end index
            end_index = start_index + self.chunk_size
            
            # If we're not at the end, try to break at a natural boundary
            if end_index < text_length:
                # Look for separator within the chunk
                last_separator = text.rfind(
                    self.separator,
                    start_index,
                    end_index
                )
                
                if last_separator > start_index:
                    end_index = last_separator + len(self.separator)
            
            # Extract chunk
            chunk_text = text[start_index:end_index].strip()
            
            # Skip chunks that are too small (unless it's the last chunk)
            if len(chunk_text) >= self.min_chunk_size or end_index >= text_length:
                chunk = Chunk(
                    content=chunk_text,
                    chunk_id=f"{document_id}_chunk_{chunk_counter}",
                    document_id=document_id,
                    start_index=start_index,
                    end_index=end_index,
                    metadata={
                        **metadata,
                        "chunk_number": chunk_counter,
                        "chunk_size": len(chunk_text),
                    }
                )
                chunks.append(chunk)
                chunk_counter += 1
            
            # Move start index forward (with overlap)
            start_index = end_index - self.chunk_overlap
            
            # Prevent infinite loop
            if start_index >= text_length:
                break
        
        return chunks
    
    def chunk_by_sentences(
        self,
        text: str,
        document_id: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> List[Chunk]:
        """
        Split text by sentences, combining into chunks of appropriate size
        """
        import re
        
        # Split into sentences
        sentences = re.split(r'(?<=[.!?])\s+', text)
        
        chunks = []
        current_chunk = []
        current_length = 0
        chunk_counter = 0
        start_index = 0
        
        for sentence in sentences:
            sentence_length = len(sentence)
            
            # If adding this sentence exceeds chunk size, save current chunk
            if current_length + sentence_length > self.chunk_size and current_chunk:
                chunk_text = " ".join(current_chunk)
                chunk = Chunk(
                    content=chunk_text,
                    chunk_id=f"{document_id}_chunk_{chunk_counter}",
                    document_id=document_id,
                    start_index=start_index,
                    end_index=start_index + len(chunk_text),
                    metadata={
                        **(metadata or {}),
                        "chunk_number": chunk_counter,
                        "sentence_count": len(current_chunk),
                    }
                )
                chunks.append(chunk)
                chunk_counter += 1
                
                # Start new chunk with overlap
                overlap_start = max(0, len(current_chunk) - 3)
                current_chunk = current_chunk[overlap_start:]
                current_length = sum(len(s) for s in current_chunk)
                start_index = text.find(chunk_text[-50:]) if chunk_text else start_index
            
            current_chunk.append(sentence)
            current_length += sentence_length
        
        # Add remaining chunk
        if current_chunk:
            chunk_text = " ".join(current_chunk)
            chunk = Chunk(
                content=chunk_text,
                chunk_id=f"{document_id}_chunk_{chunk_counter}",
                document_id=document_id,
                start_index=start_index,
                end_index=start_index + len(chunk_text),
                metadata={
                    **(metadata or {}),
                    "chunk_number": chunk_counter,
                    "sentence_count": len(current_chunk),
                }
            )
            chunks.append(chunk)
        
        return chunks
    
    def chunk_by_paragraphs(
        self,
        text: str,
        document_id: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> List[Chunk]:
        """
        Split text by paragraphs, combining into chunks if needed
        """
        paragraphs = text.split('\n\n')
        paragraphs = [p.strip() for p in paragraphs if p.strip()]
        
        chunks = []
        current_chunk = []
        current_length = 0
        chunk_counter = 0
        global_start = 0
        
        for para in paragraphs:
            para_length = len(para)
            
            if current_length + para_length > self.chunk_size and current_chunk:
                chunk_text = "\n\n".join(current_chunk)
                chunk = Chunk(
                    content=chunk_text,
                    chunk_id=f"{document_id}_chunk_{chunk_counter}",
                    document_id=document_id,
                    start_index=global_start,
                    end_index=global_start + len(chunk_text),
                    metadata={
                        **(metadata or {}),
                        "chunk_number": chunk_counter,
                        "paragraph_count": len(current_chunk),
                    }
                )
                chunks.append(chunk)
                chunk_counter += 1
                
                # Keep last paragraph for overlap
                current_chunk = [current_chunk[-1]] if len(current_chunk) > 1 else []
                current_length = sum(len(p) for p in current_chunk)
                global_start = text.find(current_chunk[-1]) if current_chunk else global_start
            
            current_chunk.append(para)
            current_length += para_length
        
        # Add remaining chunk
        if current_chunk:
            chunk_text = "\n\n".join(current_chunk)
            chunk = Chunk(
                content=chunk_text,
                chunk_id=f"{document_id}_chunk_{chunk_counter}",
                document_id=document_id,
                start_index=global_start,
                end_index=global_start + len(chunk_text),
                metadata={
                    **(metadata or {}),
                    "chunk_number": chunk_counter,
                    "paragraph_count": len(current_chunk),
                }
            )
            chunks.append(chunk)
        
        return chunks
    
    def get_chunk_stats(self, chunks: List[Chunk]) -> Dict[str, Any]:
        """Get statistics about chunks"""
        if not chunks:
            return {"total_chunks": 0}
        
        sizes = [len(c.content) for c in chunks]
        
        return {
            "total_chunks": len(chunks),
            "avg_chunk_size": sum(sizes) / len(sizes),
            "min_chunk_size": min(sizes),
            "max_chunk_size": max(sizes),
            "total_characters": sum(sizes),
        }


class RecursiveCharacterChunker(TextChunker):
    """
    Advanced chunker that recursively splits by different separators
    """
    
    def __init__(
        self,
        chunk_size: int = 512,
        chunk_overlap: int = 50,
        separators: Optional[List[str]] = None
    ):
        super().__init__(chunk_size=chunk_size, chunk_overlap=chunk_overlap)
        self.separators = separators or [
            "\n\n",  # Paragraph
            "\n",    # Line
            ". ",    # Sentence
            "! ",    # Sentence
            "? ",    # Sentence
            " ",     # Word
            ""       # Character
        ]
    
    def chunk_text(
        self,
        text: str,
        document_id: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> List[Chunk]:
        """
        Recursively split text using multiple separators
        """
        return self._recursive_split(
            text=text,
            document_id=document_id,
            metadata=metadata,
            separators=self.separators,
            chunk_counter=0
        )
    
    def _recursive_split(
        self,
        text: str,
        document_id: str,
        metadata: Optional[Dict[str, Any]],
        separators: List[str],
        chunk_counter: int
    ) -> List[Chunk]:
        """Recursively split text"""
        chunks = []
        
        # Base case: text is small enough
        if len(text) <= self.chunk_size:
            if len(text) >= self.min_chunk_size:
                chunk = Chunk(
                    content=text.strip(),
                    chunk_id=f"{document_id}_chunk_{chunk_counter}",
                    document_id=document_id,
                    start_index=0,
                    end_index=len(text),
                    metadata={
                        **(metadata or {}),
                        "chunk_number": chunk_counter,
                    }
                )
                chunks.append(chunk)
            return chunks
        
        # Try to split by current separator
        separator = separators[0] if separators else ""
        remaining_separators = separators[1:] if separators else []
        
        if separator:
            splits = text.split(separator)
        else:
            splits = list(text)
        
        # If splitting didn't help, try next separator
        if len(splits) == 1 and remaining_separators:
            return self._recursive_split(
                text=text,
                document_id=document_id,
                metadata=metadata,
                separators=remaining_separators,
                chunk_counter=chunk_counter
            )
        
        # Process splits
        current_chunk = []
        current_length = 0
        local_counter = 0
        
        for split in splits:
            split_with_sep = split + separator if separator else split
            
            if current_length + len(split_with_sep) <= self.chunk_size:
                current_chunk.append(split_with_sep)
                current_length += len(split_with_sep)
            else:
                # Save current chunk
                if current_chunk:
                    chunk_text = "".join(current_chunk).strip()
                    if len(chunk_text) >= self.min_chunk_size:
                        chunk = Chunk(
                            content=chunk_text,
                            chunk_id=f"{document_id}_chunk_{chunk_counter + local_counter}",
                            document_id=document_id,
                            start_index=0,
                            end_index=len(chunk_text),
                            metadata={
                                **(metadata or {}),
                                "chunk_number": chunk_counter + local_counter,
                            }
                        )
                        chunks.append(chunk)
                        local_counter += 1
                
                # Start new chunk with overlap
                overlap_text = "".join(current_chunk[-3:]) if len(current_chunk) > 3 else ""
                current_chunk = [overlap_text, split_with_sep] if overlap_text else [split_with_sep]
                current_length = sum(len(c) for c in current_chunk)
        
        # Add remaining chunk
        if current_chunk:
            chunk_text = "".join(current_chunk).strip()
            if len(chunk_text) >= self.min_chunk_size:
                chunk = Chunk(
                    content=chunk_text,
                    chunk_id=f"{document_id}_chunk_{chunk_counter + local_counter}",
                    document_id=document_id,
                    start_index=0,
                    end_index=len(chunk_text),
                    metadata={
                        **(metadata or {}),
                        "chunk_number": chunk_counter + local_counter,
                    }
                )
                chunks.append(chunk)
        
        return chunks
