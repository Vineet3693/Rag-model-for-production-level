"""Integration tests for Firebase flow."""
import pytest
from unittest.mock import MagicMock, AsyncMock, patch
from backend.app.firebase.firestore_client import FirestoreClient
from backend.app.firebase.storage_client import StorageClient


class TestFirebaseFlowIntegration:
    """Integration tests for Firebase operations."""

    @pytest.fixture
    def mock_firestore(self):
        """Mock Firestore client."""
        mock_db = MagicMock()
        mock_collection = MagicMock()
        mock_document = MagicMock()
        
        mock_document.get = AsyncMock(
            return_value=MagicMock(
                exists=True,
                to_dict=lambda: {"name": "Test User", "email": "test@example.com"}
            )
        )
        mock_document.set = AsyncMock(return_value=None)
        mock_document.update = AsyncMock(return_value=None)
        mock_document.delete = AsyncMock(return_value=None)
        
        mock_collection.document = MagicMock(return_value=mock_document)
        mock_collection.add = AsyncMock(return_value=(MagicMock(id="doc_id"), None))
        mock_collection.where = MagicMock(return_value=mock_collection)
        mock_collection.order_by = MagicMock(return_value=mock_collection)
        mock_collection.limit = MagicMock(return_value=mock_collection)
        mock_collection.get = AsyncMock(
            return_value=[
                MagicMock(id="doc1", to_dict=lambda: {"field": "value1"}),
                MagicMock(id="doc2", to_dict=lambda: {"field": "value2"})
            ]
        )
        
        mock_db.collection = MagicMock(return_value=mock_collection)
        return mock_db

    @pytest.fixture
    def firestore_client(self, mock_firestore):
        """Create FirestoreClient with mocked backend."""
        with patch('firebase_admin.firestore.client', return_value=mock_firestore):
            yield FirestoreClient()

    @pytest.mark.asyncio
    async def test_create_document(self, firestore_client, mock_firestore):
        """Test creating a document in Firestore."""
        collection = "users"
        data = {"name": "New User", "email": "new@example.com"}
        
        doc_id = await firestore_client.create(collection, data)
        
        assert doc_id is not None
        mock_firestore.collection(collection).add.assert_called_once()

    @pytest.mark.asyncio
    async def test_read_document(self, firestore_client, mock_firestore):
        """Test reading a document from Firestore."""
        collection = "users"
        doc_id = "test_user_123"
        
        data = await firestore_client.read(collection, doc_id)
        
        assert data is not None
        assert data["name"] == "Test User"

    @pytest.mark.asyncio
    async def test_update_document(self, firestore_client, mock_firestore):
        """Test updating a document in Firestore."""
        collection = "users"
        doc_id = "test_user_123"
        data = {"name": "Updated Name"}
        
        success = await firestore_client.update(collection, doc_id, data)
        
        assert success is True
        mock_firestore.collection(collection).document(doc_id).update.assert_called_once()

    @pytest.mark.asyncio
    async def test_delete_document(self, firestore_client, mock_firestore):
        """Test deleting a document from Firestore."""
        collection = "users"
        doc_id = "test_user_123"
        
        success = await firestore_client.delete(collection, doc_id)
        
        assert success is True
        mock_firestore.collection(collection).document(doc_id).delete.assert_called_once()

    @pytest.mark.asyncio
    async def test_query_documents(self, firestore_client, mock_firestore):
        """Test querying documents from Firestore."""
        collection = "users"
        filters = [{"field": "status", "op": "==", "value": "active"}]
        
        results = await firestore_client.query(collection, filters)
        
        assert len(results) == 2
        assert all(isinstance(r, dict) for r in results)


class TestStorageFlowIntegration:
    """Integration tests for Firebase Storage operations."""

    @pytest.fixture
    def mock_storage_bucket(self):
        """Mock Storage bucket."""
        mock_blob = MagicMock()
        mock_blob.upload_from_string = AsyncMock(return_value=None)
        mock_blob.upload_from_file = AsyncMock(return_value=None)
        mock_blob.download_to_filename = AsyncMock(return_value=None)
        mock_blob.download_as_bytes = AsyncMock(return_value=b"file content")
        mock_blob.delete = AsyncMock(return_value=None)
        mock_blob.generate_signed_url = MagicMock(return_value="https://signed.url/file")
        
        mock_bucket = MagicMock()
        mock_bucket.blob = MagicMock(return_value=mock_blob)
        return mock_bucket

    @pytest.fixture
    def storage_client(self, mock_storage_bucket):
        """Create StorageClient with mocked backend."""
        with patch('firebase_admin.storage.bucket', return_value=mock_storage_bucket):
            yield StorageClient()

    @pytest.mark.asyncio
    async def test_upload_file(self, storage_client, mock_storage_bucket):
        """Test uploading a file to Storage."""
        file_content = b"Test file content"
        destination = "uploads/test.pdf"
        
        success = await storage_client.upload(file_content, destination)
        
        assert success is True
        mock_storage_bucket.blob(destination).upload_from_string.assert_called_once()

    @pytest.mark.asyncio
    async def test_download_file(self, storage_client, mock_storage_bucket):
        """Test downloading a file from Storage."""
        source = "uploads/test.pdf"
        
        content = await storage_client.download(source)
        
        assert content == b"file content"

    @pytest.mark.asyncio
    async def test_get_signed_url(self, storage_client, mock_storage_bucket):
        """Test generating signed URL for file."""
        blob_path = "uploads/test.pdf"
        
        url = await storage_client.get_signed_url(blob_path, expiration=3600)
        
        assert url is not None
        assert url.startswith("https://")

    @pytest.mark.asyncio
    async def test_delete_file(self, storage_client, mock_storage_bucket):
        """Test deleting a file from Storage."""
        blob_path = "uploads/test.pdf"
        
        success = await storage_client.delete(blob_path)
        
        assert success is True
        mock_storage_bucket.blob(blob_path).delete.assert_called_once()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
