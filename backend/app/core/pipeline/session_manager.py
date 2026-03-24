"""
Session Manager Module
Tracks user sessions and conversation history
"""
from typing import List, Dict, Any, Optional
from datetime import datetime


class SessionManager:
    """Manages user sessions and conversation history"""
    
    def __init__(self, max_history: int = 10):
        self.sessions: Dict[str, Dict[str, Any]] = {}
        self.max_history = max_history
    
    def create_session(self, session_id: str, user_uid: str) -> Dict[str, Any]:
        session = {
            "session_id": session_id,
            "user_uid": user_uid,
            "created_at": datetime.utcnow().isoformat(),
            "last_active": datetime.utcnow().isoformat(),
            "messages": [],
            "metadata": {}
        }
        self.sessions[session_id] = session
        return session
    
    def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        return self.sessions.get(session_id)
    
    def add_message(
        self,
        session_id: str,
        role: str,
        content: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> bool:
        session = self.sessions.get(session_id)
        if not session:
            return False
        
        message = {
            "role": role,
            "content": content,
            "timestamp": datetime.utcnow().isoformat(),
            "metadata": metadata or {}
        }
        
        session["messages"].append(message)
        session["last_active"] = datetime.utcnow().isoformat()
        
        # Trim history if needed
        if len(session["messages"]) > self.max_history:
            session["messages"] = session["messages"][-self.max_history:]
        
        return True
    
    def get_conversation_history(self, session_id: str) -> List[Dict[str, str]]:
        session = self.sessions.get(session_id)
        if not session:
            return []
        
        return [
            {"role": msg["role"], "content": msg["content"]}
            for msg in session["messages"]
        ]
    
    def end_session(self, session_id: str) -> bool:
        if session_id in self.sessions:
            del self.sessions[session_id]
            return True
        return False
