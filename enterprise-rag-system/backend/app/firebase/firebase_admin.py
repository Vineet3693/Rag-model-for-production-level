"""
Firebase Admin SDK Initialization
"""

import os
import firebase_admin
from firebase_admin import credentials, firestore, storage, auth


def initialize_firebase():
    """Initialize Firebase Admin SDK"""
    
    # Check if already initialized
    if not firebase_admin._apps:
        # Get credentials from environment
        project_id = os.getenv("FIREBASE_PROJECT_ID")
        private_key = os.getenv("FIREBASE_PRIVATE_KEY", "").replace("\\n", "\n")
        client_email = os.getenv("FIREBASE_CLIENT_EMAIL")
        
        if not all([project_id, private_key, client_email]):
            print("⚠️  Firebase credentials not found. Using mock mode.")
            return None
        
        # Create credentials
        cred = credentials.Certificate({
            "type": "service_account",
            "project_id": project_id,
            "private_key": private_key,
            "client_email": client_email,
            "token_uri": "https://oauth2.googleapis.com/token",
        })
        
        # Initialize app
        firebase_admin.initialize_app(
            cred,
            {
                'storageBucket': os.getenv("FIREBASE_STORAGE_BUCKET"),
                'databaseURL': os.getenv("FIREBASE_DATABASE_URL"),
            }
        )
        
        print("✅ Firebase Admin SDK initialized")
        return True
    
    return False


def get_firestore_client() -> firestore.Client:
    """Get Firestore client instance"""
    return firestore.client()


def get_storage_client() -> storage.Client:
    """Get Storage client instance"""
    return storage.client()


def verify_token(token: str) -> dict:
    """Verify Firebase ID token"""
    try:
        decoded_token = auth.verify_id_token(token)
        return decoded_token
    except Exception as e:
        raise ValueError(f"Invalid token: {str(e)}")
