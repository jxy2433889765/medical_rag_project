from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

class QARequest(BaseModel):
    """问答请求入参"""
    # 强制校验：不能为空，最少2个字符，最多1000个字符，防止恶意长文本爆内存
    query: str = Field(..., min_length=2, max_length=1000, description="用户提问")
    session_id: Optional[str] = Field(None, description="会话ID，用于关联多轮对话上下文")
    # 强制校验：top_k 必须在 1 到 10 之间
    top_k: int = Field(default=3, ge=1, le=10, description="期望检索的文献数量")
    enable_eval: bool = Field(default=False, description="是否启用证据评估器")
    enable_review: bool = Field(default=False, description="是否启用批判性审查器")

class SourceDocument(BaseModel):
    """引用的参考文献模型"""
    evidence_id: str
    source_title: str
    chunk_id: str

class QAResponseData(BaseModel):
    """问答出参数据模型"""
    session_id: str
    answer: str
    sources: List[SourceDocument]
    metrics: Dict[str, Any] = Field(default_factory=dict, description="生成耗时等监控指标")