"""Firestore Client"""
from firebase_admin import firestore
from typing import Dict, Any, List, Optional


class FirestoreClient:
    def __init__(self):
        self._db = None
    
    def _get_db(self):
        if self._db is None:
            self._db = firestore.client()
        return self._db
    
    async def create(self, collection: str, data: Dict[str, Any]) -> str:
        db = self._get_db()
        doc_ref = db.collection(collection).document()
        doc_ref.set(data)
        return doc_ref.id
    
    async def read(self, collection: str, doc_id: str) -> Optional[Dict[str, Any]]:
        db = self._get_db()
        doc = db.collection(collection).document(doc_id).get()
        return doc.to_dict() if doc.exists else None
    
    async def update(self, collection: str, doc_id: str, data: Dict[str, Any]) -> bool:
        db = self._get_db()
        db.collection(collection).document(doc_id).update(data)
        return True
    
    async def delete(self, collection: str, doc_id: str) -> bool:
        db = self._get_db()
        db.collection(collection).document(doc_id).delete()
        return True
    
    async def query(self, collection: str, filters: Dict[str, Any], limit: int = 50) -> List[Dict[str, Any]]:
        db = self._get_db()
        query = db.collection(collection)
        for key, value in filters.items():
            query = query.where(key, "==", value)
        query = query.limit(limit)
        docs = query.stream()
        return [{"id": doc.id, **doc.to_dict()} for doc in docs]
