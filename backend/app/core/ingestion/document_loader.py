"""
Document Loader Module
Loads documents from various formats (PDF, DOCX, CSV, TXT, etc.)
"""
import io
from pathlib import Path
from typing import List, Dict, Any, Optional, Union
from abc import ABC, abstractmethod


class Document:
    """Represents a loaded document with content and metadata"""
    
    def __init__(
        self,
        content: str,
        metadata: Dict[str, Any],
        source: str,
        file_type: str
    ):
        self.content = content
        self.metadata = metadata
        self.source = source
        self.file_type = file_type
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "content": self.content,
            "metadata": self.metadata,
            "source": self.source,
            "file_type": self.file_type
        }


class BaseLoader(ABC):
    """Abstract base class for document loaders"""
    
    @abstractmethod
    def load(self, file_path: Union[str, Path, bytes]) -> List[Document]:
        pass
    
    @abstractmethod
    def supported_extensions(self) -> List[str]:
        pass


class PDFLoader(BaseLoader):
    """Loader for PDF documents using PyMuPDF"""
    
    def supported_extensions(self) -> List[str]:
        return [".pdf"]
    
    def load(self, file_path: Union[str, Path, bytes]) -> List[Document]:
        try:
            import fitz  # PyMuPDF
            
            if isinstance(file_path, bytes):
                doc = fitz.open(stream=file_path, filetype="pdf")
                source = "bytes_stream"
            else:
                doc = fitz.open(file_path)
                source = str(file_path)
            
            documents = []
            full_text = []
            
            for page_num, page in enumerate(doc):
                text = page.get_text()
                full_text.append(f"--- Page {page_num + 1} ---\n{text}")
            
            doc.close()
            
            metadata = {
                "total_pages": len(doc),
                "source": source,
            }
            
            documents.append(Document(
                content="\n\n".join(full_text),
                metadata=metadata,
                source=source,
                file_type="pdf"
            ))
            
            return documents
            
        except ImportError:
            raise ImportError("PyMuPDF not installed. Run: pip install pymupdf")
        except Exception as e:
            raise Exception(f"Error loading PDF: {str(e)}")


class DOCXLoader(BaseLoader):
    """Loader for Word documents using python-docx"""
    
    def supported_extensions(self) -> List[str]:
        return [".docx"]
    
    def load(self, file_path: Union[str, Path, bytes]) -> List[Document]:
        try:
            from docx import Document as DocxDocument
            
            if isinstance(file_path, bytes):
                doc = DocxDocument(io.BytesIO(file_path))
                source = "bytes_stream"
            else:
                doc = DocxDocument(file_path)
                source = str(file_path)
            
            paragraphs = [para.text for para in doc.paragraphs if para.text.strip()]
            
            metadata = {
                "total_paragraphs": len(paragraphs),
                "source": source,
            }
            
            return [Document(
                content="\n\n".join(paragraphs),
                metadata=metadata,
                source=source,
                file_type="docx"
            )]
            
        except ImportError:
            raise ImportError("python-docx not installed. Run: pip install python-docx")
        except Exception as e:
            raise Exception(f"Error loading DOCX: {str(e)}")


class CSVLoader(BaseLoader):
    """Loader for CSV files"""
    
    def supported_extensions(self) -> List[str]:
        return [".csv"]
    
    def load(self, file_path: Union[str, Path, bytes]) -> List[Document]:
        try:
            import csv
            
            if isinstance(file_path, bytes):
                content = io.StringIO(file_path.decode('utf-8'))
                source = "bytes_stream"
            else:
                content = open(file_path, 'r', encoding='utf-8')
                source = str(file_path)
            
            reader = csv.DictReader(content)
            rows = list(reader)
            
            if hasattr(content, 'close'):
                content.close()
            
            # Convert to text format
            text_rows = []
            for row in rows:
                row_text = "\n".join([f"{k}: {v}" for k, v in row.items()])
                text_rows.append(row_text)
            
            metadata = {
                "total_rows": len(rows),
                "columns": list(rows[0].keys()) if rows else [],
                "source": source,
            }
            
            return [Document(
                content="\n\n--- Row Separator ---\n\n".join(text_rows),
                metadata=metadata,
                source=source,
                file_type="csv"
            )]
            
        except Exception as e:
            raise Exception(f"Error loading CSV: {str(e)}")


class TextLoader(BaseLoader):
    """Loader for plain text files"""
    
    def supported_extensions(self) -> List[str]:
        return [".txt", ".md", ".text"]
    
    def load(self, file_path: Union[str, Path, bytes]) -> List[Document]:
        try:
            if isinstance(file_path, bytes):
                content = file_path.decode('utf-8')
                source = "bytes_stream"
            else:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                source = str(file_path)
            
            metadata = {
                "character_count": len(content),
                "line_count": len(content.splitlines()),
                "source": source,
            }
            
            return [Document(
                content=content,
                metadata=metadata,
                source=source,
                file_type="text"
            )]
            
        except Exception as e:
            raise Exception(f"Error loading text file: {str(e)}")


class DocumentLoaderFactory:
    """Factory for creating appropriate document loaders"""
    
    _loaders: Dict[str, BaseLoader] = {
        "pdf": PDFLoader(),
        "docx": DOCXLoader(),
        "csv": CSVLoader(),
        "text": TextLoader(),
    }
    
    @classmethod
    def get_loader(cls, file_extension: str) -> Optional[BaseLoader]:
        """Get appropriate loader for file extension"""
        ext = file_extension.lower().lstrip('.')
        return cls._loaders.get(ext)
    
    @classmethod
    def load_document(
        cls,
        file_path: Union[str, Path, bytes],
        file_extension: Optional[str] = None
    ) -> List[Document]:
        """Load document using appropriate loader"""
        
        if file_extension is None:
            if isinstance(file_path, (str, Path)):
                file_extension = Path(file_path).suffix
            else:
                raise ValueError("File extension required for byte streams")
        
        loader = cls.get_loader(file_extension)
        if loader is None:
            raise ValueError(f"Unsupported file type: {file_extension}")
        
        return loader.load(file_path)
    
    @classmethod
    def register_loader(cls, extension: str, loader: BaseLoader):
        """Register a custom loader"""
        cls._loaders[extension.lower().lstrip('.')] = loader
