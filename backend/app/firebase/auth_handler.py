"""Firebase Auth Handler"""
from firebase_admin import auth
from typing import Optional, Dict, Any


class FirebaseAuthHandler:
    def __init__(self):
        pass
    
    async def verify_token(self, token: str) -> Optional[Dict[str, Any]]:
        try:
            decoded = auth.verify_id_token(token)
            return decoded
        except Exception as e:
            print(f"Token verification failed: {e}")
            return None
    
    async def get_user(self, uid: str) -> Optional[Dict[str, Any]]:
        try:
            user = auth.get_user(uid)
            return {"uid": user.uid, "email": user.email, "display_name": user.display_name}
        except Exception:
            return None
