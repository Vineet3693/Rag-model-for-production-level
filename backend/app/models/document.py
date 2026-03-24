"""Document Model"""
from pydantic import BaseModel, Field
from typing import Dict, Any, Optional, List
from datetime import datetime


class Document(BaseModel):
    id: str
    filename: str
    file_type: str
    file_size: int
    user_uid: str
    content_hash: str
    metadata: Dict[str, Any] = {}
    created_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())
    updated_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())
    status: str = "processed"


class DocumentCreate(BaseModel):
    filename: str
    file_type: str
    content: str
    metadata: Optional[Dict[str, Any]] = None


class DocumentList(BaseModel):
    documents: List[Document]
    total: int
    page: int
    limit: int
