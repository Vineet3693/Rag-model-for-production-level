"""Firebase Storage Client"""
from firebase_admin import storage
from typing import Optional, Dict, Any
from datetime import datetime


class FirebaseStorageClient:
    def __init__(self):
        self._bucket = None
    
    def _get_bucket(self):
        if self._bucket is None:
            self._bucket = storage.bucket()
        return self._bucket
    
    async def upload(self, blob_name: str, content: bytes, content_type: str = "application/octet-stream") -> str:
        bucket = self._get_bucket()
        blob = bucket.blob(blob_name)
        blob.upload_from_string(content, content_type=content_type)
        return blob.public_url
    
    async def download(self, blob_name: str) -> Optional[bytes]:
        bucket = self._get_bucket()
        blob = bucket.blob(blob_name)
        return blob.download_as_bytes()
    
    async def delete(self, blob_name: str) -> bool:
        bucket = self._get_bucket()
        blob = bucket.blob(blob_name)
        blob.delete()
        return True
    
    async def get_url(self, blob_name: str, expiration_minutes: int = 60) -> str:
        bucket = self._get_bucket()
        blob = bucket.blob(blob_name)
        url = blob.generate_signed_url(version="v4", expiration=datetime.utcnow().replace(minute=datetime.utcnow().minute + expiration_minutes), method="GET")
        return url
