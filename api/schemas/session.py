from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

class Message(BaseModel):
    role: str = Field(..., description="角色: user 或 assistant")
    content: str = Field(..., description="消息内容")
    timestamp: datetime = Field(default_factory=datetime.now)

class SessionCreate(BaseModel):
    user_id: Optional[str] = "default_user"

class SessionInfo(BaseModel):
    session_id: str
    history: List[Message]
    created_at: datetime