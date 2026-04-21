from pydantic import BaseModel
from typing import Dict

class OperationalStats(BaseModel):
    # 问答统计
    total_requests: int
    avg_latency: float
    success_rate: float
    # 资产统计
    total_docs: int
    index_size_kb: float
    update_count: int
    # 组件健康度
    health_status: Dict[str, str] # {"llm": "healthy", "vector_db": "unhealthy"}