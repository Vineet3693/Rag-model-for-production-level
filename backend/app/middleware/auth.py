"""
Firebase Authentication Middleware
Verifies Firebase ID tokens and attaches user info to request state
"""
import firebase_admin
from firebase_admin import auth
from fastapi import Request, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Optional

security = HTTPBearer()


async def verify_firebase_token(
    request: Request,
    credentials: HTTPAuthorizationCredentials = security
) -> dict:
    """
    Verify Firebase ID token from Authorization header
    Returns decoded token claims
    """
    try:
        token = credentials.credentials
        decoded_token = auth.verify_id_token(token)
        request.state.user = decoded_token
        return decoded_token
    except auth.ExpiredIdTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired"
        )
    except auth.InvalidIdTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Authentication failed: {str(e)}"
        )


async def get_current_user(request: Request) -> Optional[dict]:
    """
    Get current user from request state if authenticated
    """
    return getattr(request.state, 'user', None)


async def require_auth(request: Request) -> dict:
    """
    Require authentication - raises exception if not authenticated
    """
    user = await get_current_user(request)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required"
        )
    return user
