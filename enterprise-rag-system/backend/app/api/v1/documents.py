"""
Documents Endpoint - POST /api/v1/documents
"""

from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from pydantic import BaseModel
from typing import Optional, List
import os

router = APIRouter()


class DocumentUploadResponse(BaseModel):
    document_id: str
    filename: str
    status: str
    message: str


class DocumentListResponse(BaseModel):
    documents: List[dict]
    total: int


@router.post("/upload", response_model=DocumentUploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    user_id: str = Form(...),
    tags: Optional[str] = Form(None),
):
    """
    Upload a document for ingestion.
    
    Supported formats: PDF, DOCX, TXT, CSV, MD
    """
    allowed_extensions = {".pdf", ".docx", ".txt", ".csv", ".md"}
    file_ext = os.path.splitext(file.filename)[1].lower()
    
    if file_ext not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type. Allowed: {allowed_extensions}"
        )
    
    try:
        # Save to temporary location
        temp_path = f"/tmp/{file.filename}"
        with open(temp_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        # TODO: Process document through ingestion pipeline
        # from app.core.ingestion.document_loader import load_document
        # result = await load_document(temp_path, user_id, tags)
        
        return DocumentUploadResponse(
            document_id="doc_123",  # TODO: Generate real ID
            filename=file.filename,
            status="processing",
            message="Document uploaded successfully and queued for processing",
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Upload failed: {str(e)}"
        )


@router.get("", response_model=DocumentListResponse)
async def list_documents(
    user_id: Optional[str] = None,
    limit: int = 50,
    offset: int = 0,
):
    """
    List all uploaded documents.
    """
    # TODO: Fetch from Firestore
    return DocumentListResponse(
        documents=[],
        total=0,
    )


@router.delete("/{document_id}")
async def delete_document(document_id: str):
    """
    Delete a document and its embeddings.
    """
    # TODO: Implement deletion
    return {"status": "success", "message": f"Document {document_id} deleted"}
