"""
Firestore Metadata Module
Saves and retrieves chunk metadata from Firestore
"""
from typing import Dict, Any, List, Optional
from datetime import datetime
import os


class FirestoreMetadata:
    """
    Manages metadata storage in Firestore
    """
    
    def __init__(
        self,
        project_id: str = None,
        chunks_collection: str = "chunks",
        documents_collection: str = "documents"
    ):
        self.project_id = project_id or os.getenv("FIREBASE_PROJECT_ID")
        self.chunks_collection = chunks_collection
        self.documents_collection = documents_collection
        self._db = None
    
    def _get_db(self):
        """Get Firestore database client"""
        if self._db is None:
            from firebase_admin import firestore
            self._db = firestore.client()
        return self._db
    
    async def save_chunk_metadata(
        self,
        chunk_id: str,
        metadata: Dict[str, Any]
    ) -> bool:
        """Save metadata for a single chunk"""
        try:
            db = self._get_db()
            
            doc_ref = db.collection(self.chunks_collection).document(chunk_id)
            
            # Add timestamp
            metadata['updated_at'] = datetime.utcnow().isoformat()
            
            doc_ref.set(metadata, merge=True)
            return True
            
        except Exception as e:
            print(f"Error saving chunk metadata: {e}")
            return False
    
    async def save_chunks_batch(
        self,
        chunks: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Save multiple chunks in a batch"""
        try:
            db = self._get_db()
            batch = db.batch()
            
            success_count = 0
            failed_ids = []
            
            for chunk in chunks:
                chunk_id = chunk.get('chunk_id')
                if not chunk_id:
                    continue
                
                doc_ref = db.collection(self.chunks_collection).document(chunk_id)
                
                # Add timestamp
                chunk_data = {**chunk, 'updated_at': datetime.utcnow().isoformat()}
                
                batch.set(doc_ref, chunk_data, merge=True)
                success_count += 1
            
            batch.commit()
            
            return {
                "success": True,
                "saved_count": success_count,
                "failed_ids": failed_ids
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "saved_count": 0
            }
    
    async def get_chunk_metadata(
        self,
        chunk_id: str
    ) -> Optional[Dict[str, Any]]:
        """Retrieve metadata for a single chunk"""
        try:
            db = self._get_db()
            doc_ref = db.collection(self.chunks_collection).document(chunk_id)
            doc = doc_ref.get()
            
            if doc.exists:
                return doc.to_dict()
            return None
            
        except Exception as e:
            print(f"Error getting chunk metadata: {e}")
            return None
    
    async def search_chunks(
        self,
        filters: Dict[str, Any],
        limit: int = 10,
        order_by: str = "created_at",
        descending: bool = True
    ) -> List[Dict[str, Any]]:
        """Search chunks by metadata filters"""
        try:
            db = self._get_db()
            query = db.collection(self.chunks_collection)
            
            # Apply filters
            for key, value in filters.items():
                query = query.where(key, "==", value)
            
            # Order results
            if order_by:
                query = query.order_by(order_by, direction="DESCENDING" if descending else "ASCENDING")
            
            # Limit results
            query = query.limit(limit)
            
            results = []
            docs = query.stream()
            
            for doc in docs:
                results.append({
                    "id": doc.id,
                    **doc.to_dict()
                })
            
            return results
            
        except Exception as e:
            print(f"Error searching chunks: {e}")
            return []
    
    async def save_document_metadata(
        self,
        document_id: str,
        metadata: Dict[str, Any]
    ) -> bool:
        """Save metadata for a document"""
        try:
            db = self._get_db()
            
            doc_ref = db.collection(self.documents_collection).document(document_id)
            
            # Add timestamps
            now = datetime.utcnow().isoformat()
            if 'created_at' not in metadata:
                metadata['created_at'] = now
            metadata['updated_at'] = now
            
            doc_ref.set(metadata, merge=True)
            return True
            
        except Exception as e:
            print(f"Error saving document metadata: {e}")
            return False
    
    async def get_document_metadata(
        self,
        document_id: str
    ) -> Optional[Dict[str, Any]]:
        """Retrieve metadata for a document"""
        try:
            db = self._get_db()
            doc_ref = db.collection(self.documents_collection).document(document_id)
            doc = doc_ref.get()
            
            if doc.exists:
                return doc.to_dict()
            return None
            
        except Exception as e:
            print(f"Error getting document metadata: {e}")
            return None
    
    async def list_user_documents(
        self,
        user_uid: str,
        limit: int = 50
    ) -> List[Dict[str, Any]]:
        """List all documents for a user"""
        try:
            db = self._get_db()
            query = (
                db.collection(self.documents_collection)
                .where("user_uid", "==", user_uid)
                .order_by("created_at", direction="DESCENDING")
                .limit(limit)
            )
            
            results = []
            docs = query.stream()
            
            for doc in docs:
                results.append({
                    "id": doc.id,
                    **doc.to_dict()
                })
            
            return results
            
        except Exception as e:
            print(f"Error listing user documents: {e}")
            return []
    
    async def delete_chunk_metadata(
        self,
        chunk_id: str
    ) -> bool:
        """Delete metadata for a chunk"""
        try:
            db = self._get_db()
            doc_ref = db.collection(self.chunks_collection).document(chunk_id)
            doc_ref.delete()
            return True
        except Exception as e:
            print(f"Error deleting chunk metadata: {e}")
            return False
    
    async def delete_document_metadata(
        self,
        document_id: str
    ) -> bool:
        """Delete metadata for a document and its chunks"""
        try:
            db = self._get_db()
            
            # Delete document metadata
            doc_ref = db.collection(self.documents_collection).document(document_id)
            doc_ref.delete()
            
            # Delete associated chunks
            chunks_query = (
                db.collection(self.chunks_collection)
                .where("document_id", "==", document_id)
            )
            
            docs = chunks_query.stream()
            batch = db.batch()
            
            for doc in docs:
                batch.delete(doc.reference)
            
            batch.commit()
            
            return True
            
        except Exception as e:
            print(f"Error deleting document metadata: {e}")
            return False
