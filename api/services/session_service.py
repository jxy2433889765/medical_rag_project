import uuid
from datetime import datetime
from typing import Dict, List, Optional
from api.schemas.session import Message, SessionInfo

class SessionService:
    def __init__(self):
        # 内存存储：{session_id: SessionInfo}
        self._sessions: Dict[str, SessionInfo] = {}

    def create_session(self) -> str:
        sid = str(uuid.uuid4())
        self._sessions[sid] = SessionInfo(
            session_id=sid,
            history=[],
            created_at=datetime.now()
        )
        return sid

    def get_history(self, session_id: str) -> List[Message]:
        if session_id not in self._sessions:
            return []
        return self._sessions[session_id].history

    def add_message(self, session_id: str, role: str, content: str):
        if session_id in self._sessions:
            msg = Message(role=role, content=content)
            self._sessions[session_id].history.append(msg)

    def delete_session(self, session_id: str):
        if session_id in self._sessions:
            del self._sessions[session_id]

session_service = SessionService()