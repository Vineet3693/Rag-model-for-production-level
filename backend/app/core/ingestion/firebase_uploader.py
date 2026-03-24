"""
Firebase Storage Uploader Module
Uploads processed documents and chunks to Firebase Storage
"""
from typing import Dict, Any, List, Optional, Union
from pathlib import Path
import json
from datetime import datetime


class FirebaseStorageUploader:
    """
    Handles uploading documents and metadata to Firebase Storage
    """
    
    def __init__(self, storage_client=None):
        self.storage_client = storage_client
        self._bucket = None
    
    def _get_bucket(self):
        """Get Firebase Storage bucket"""
        if self._bucket is None:
            from firebase_admin import storage
            self._bucket = storage.bucket()
        return self._bucket
    
    async def upload_document(
        self,
        content: Union[str, bytes],
        filename: str,
        user_uid: str,
        metadata: Optional[Dict[str, Any]] = None,
        folder: str = "documents"
    ) -> Dict[str, Any]:
        """
        Upload a document to Firebase Storage
        """
        try:
            bucket = self._get_bucket()
            
            # Create storage path
            timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
            blob_name = f"{folder}/{user_uid}/{timestamp}_{filename}"
            
            blob = bucket.blob(blob_name)
            
            # Upload content
            if isinstance(content, str):
                blob.upload_from_string(content, content_type='text/plain')
            else:
                blob.upload_from_string(content, content_type='application/octet-stream')
            
            # Make publicly accessible (optional, configure based on security needs)
            # blob.make_public()
            
            # Get download URL
            download_url = blob.generate_signed_url(
                version="v4",
                expiration=datetime.utcnow().replace(hour=23, minute=59, second=59),
                method="GET"
            )
            
            upload_result = {
                "success": True,
                "blob_name": blob_name,
                "download_url": download_url,
                "filename": filename,
                "user_uid": user_uid,
                "uploaded_at": datetime.utcnow().isoformat(),
                "size": len(content) if isinstance(content, (str, bytes)) else 0,
            }
            
            if metadata:
                upload_result["metadata"] = metadata
            
            return upload_result
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "filename": filename,
                "user_uid": user_uid
            }
    
    async def upload_chunks(
        self,
        chunks: List[Dict[str, Any]],
        document_id: str,
        user_uid: str,
        folder: str = "chunks"
    ) -> List[Dict[str, Any]]:
        """
        Upload multiple chunks to Firebase Storage
        """
        results = []
        
        for chunk in chunks:
            chunk_filename = f"{document_id}_{chunk.get('chunk_id', 'unknown')}.json"
            chunk_content = json.dumps(chunk, ensure_ascii=False)
            
            result = await self.upload_document(
                content=chunk_content,
                filename=chunk_filename,
                user_uid=user_uid,
                metadata=chunk.get('metadata', {}),
                folder=folder
            )
            
            results.append(result)
        
        return results
    
    async def upload_metadata(
        self,
        document_id: str,
        metadata: Dict[str, Any],
        user_uid: str
    ) -> Dict[str, Any]:
        """
        Upload document metadata as JSON
        """
        filename = f"{document_id}_metadata.json"
        content = json.dumps(metadata, ensure_ascii=False, default=str)
        
        return await self.upload_document(
            content=content,
            filename=filename,
            user_uid=user_uid,
            folder="metadata"
        )
    
    async def download_document(
        self,
        blob_name: str
    ) -> Optional[bytes]:
        """
        Download a document from Firebase Storage
        """
        try:
            bucket = self._get_bucket()
            blob = bucket.blob(blob_name)
            return blob.download_as_bytes()
        except Exception as e:
            print(f"Error downloading document: {e}")
            return None
    
    async def delete_document(
        self,
        blob_name: str
    ) -> bool:
        """
        Delete a document from Firebase Storage
        """
        try:
            bucket = self._get_bucket()
            blob = bucket.blob(blob_name)
            blob.delete()
            return True
        except Exception as e:
            print(f"Error deleting document: {e}")
            return False
    
    async def list_documents(
        self,
        user_uid: str,
        folder: str = "documents",
        prefix: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        List all documents for a user
        """
        try:
            bucket = self._get_bucket()
            base_prefix = f"{folder}/{user_uid}/"
            
            if prefix:
                base_prefix = f"{base_prefix}{prefix}"
            
            blobs = bucket.list_blobs(prefix=base_prefix)
            
            documents = []
            for blob in blobs:
                documents.append({
                    "name": blob.name,
                    "size": blob.size,
                    "updated": blob.updated.isoformat() if blob.updated else None,
                    "md5_hash": blob.md5_hash,
                })
            
            return documents
            
        except Exception as e:
            print(f"Error listing documents: {e}")
            return []
    
    async def get_storage_stats(
        self,
        user_uid: str
    ) -> Dict[str, Any]:
        """
        Get storage usage statistics for a user
        """
        try:
            documents = await self.list_documents(user_uid)
            
            total_size = sum(doc.get('size', 0) for doc in documents)
            
            return {
                "user_uid": user_uid,
                "total_documents": len(documents),
                "total_size_bytes": total_size,
                "total_size_mb": round(total_size / (1024 * 1024), 2),
            }
            
        except Exception as e:
            return {
                "user_uid": user_uid,
                "error": str(e)
            }
