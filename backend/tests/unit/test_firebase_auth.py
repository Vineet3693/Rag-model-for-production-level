"""Unit tests for Firebase authentication."""
import pytest
from unittest.mock import MagicMock, AsyncMock, patch
from backend.app.firebase.auth_handler import FirebaseAuthHandler


class TestFirebaseAuthHandler:
    """Test cases for FirebaseAuthHandler class."""

    @pytest.fixture
    def mock_firebase_auth(self):
        """Mock Firebase Auth module."""
        with patch('firebase_admin.auth') as mock_auth:
            mock_auth.verify_id_token = AsyncMock(
                return_value={
                    "uid": "test_user_123",
                    "email": "test@example.com",
                    "name": "Test User"
                }
            )
            mock_auth.get_user = AsyncMock(
                return_value=MagicMock(
                    uid="test_user_123",
                    email="test@example.com",
                    display_name="Test User"
                )
            )
            yield mock_auth

    @pytest.fixture
    def auth_handler(self, mock_firebase_auth):
        """Create FirebaseAuthHandler instance."""
        handler = FirebaseAuthHandler()
        yield handler

    @pytest.mark.asyncio
    async def test_verify_valid_token(self, auth_handler, mock_firebase_auth):
        """Test verifying a valid Firebase token."""
        token = "valid_test_token_123"
        
        result = await auth_handler.verify_token(token)
        
        assert result["is_valid"] is True
        assert result["uid"] == "test_user_123"
        assert result["email"] == "test@example.com"

    @pytest.mark.asyncio
    async def test_verify_expired_token(self, auth_handler):
        """Test verifying an expired token."""
        with patch('firebase_admin.auth.verify_id_token') as mock_verify:
            mock_verify.side_effect = Exception("Token has expired")
            
            result = await auth_handler.verify_token("expired_token")
            
            assert result["is_valid"] is False
            assert "expired" in result.get("error", "").lower()

    @pytest.mark.asyncio
    async def test_verify_invalid_token(self, auth_handler):
        """Test verifying an invalid token."""
        with patch('firebase_admin.auth.verify_id_token') as mock_verify:
            mock_verify.side_effect = Exception("Invalid token")
            
            result = await auth_handler.verify_token("invalid_token")
            
            assert result["is_valid"] is False

    @pytest.mark.asyncio
    async def test_get_user_profile(self, auth_handler, mock_firebase_auth):
        """Test getting user profile."""
        uid = "test_user_123"
        
        profile = await auth_handler.get_user_profile(uid)
        
        assert profile is not None
        assert profile["uid"] == uid
        assert profile["email"] == "test@example.com"

    @pytest.mark.asyncio
    async def test_get_user_profile_not_found(self, auth_handler):
        """Test getting non-existent user profile."""
        with patch('firebase_admin.auth.get_user') as mock_get:
            mock_get.side_effect = Exception("User not found")
            
            profile = await auth_handler.get_user_profile("nonexistent_user")
            
            assert profile is None

    def test_extract_token_from_header(self, auth_handler):
        """Test extracting token from Authorization header."""
        header = "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
        
        token = auth_handler.extract_token_from_header(header)
        
        assert token == "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."

    def test_extract_token_no_bearer(self, auth_handler):
        """Test extracting token without Bearer prefix."""
        header = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
        
        token = auth_handler.extract_token_from_header(header)
        
        assert token == header

    def test_extract_token_none(self, auth_handler):
        """Test extracting token from None header."""
        token = auth_handler.extract_token_from_header(None)
        
        assert token is None

    @pytest.mark.asyncio
    async def test_create_custom_token(self, auth_handler):
        """Test creating custom token for user."""
        with patch('firebase_admin.auth.create_custom_token') as mock_create:
            mock_create.return_value = b"custom_token_123"
            
            token = await auth_handler.create_custom_token("user_123")
            
            assert token == b"custom_token_123"

    @pytest.mark.asyncio
    async def test_revoke_refresh_tokens(self, auth_handler):
        """Test revoking user refresh tokens."""
        with patch('firebase_admin.auth.revoke_refresh_tokens') as mock_revoke:
            mock_revoke.return_value = None
            
            await auth_handler.revoke_refresh_tokens("user_123")
            
            assert mock_revoke.called


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
