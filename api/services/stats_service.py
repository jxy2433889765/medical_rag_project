# api/services/stats_service.py
import time
import requests
from api.core.logger import logger

class StatsService:
    def __init__(self):
        self.total_requests = 0
        self.total_success = 0
        self.latencies = []
        self.update_count = 0

    def record_request(self, latency: float, success: bool):
        self.total_requests += 1
        self.latencies.append(latency)
        if success:
            self.total_success += 1

    def get_metrics(self, rag_service):
        # 计算平均耗时
        avg_t = sum(self.latencies) / len(self.latencies) if self.latencies else 0
        success_r = self.total_success / self.total_requests if self.total_requests > 0 else 0
        
        # 获取向量库状态
        doc_count = 0
        try:
            doc_count = rag_service.collection.count()
        except: pass

        return {
            "total_requests": self.total_requests,
            "avg_latency": round(avg_t, 2),
            "success_rate": round(success_r, 2),
            "total_docs": doc_count,
            "update_count": self.update_count,
            "health_status": self.check_health(rag_service)
        }

    def check_health(self, rag_service):
        status = {"llm": "unknown", "vector_db": "healthy"}
        # 检查 LLM (Ollama) 是否存活
        try:
            res = requests.get(f"{rag_service.llm_gen.base_url}/api/tags", timeout=2)
            status["llm"] = "healthy" if res.status_code == 200 else "unhealthy"
        except:
            status["llm"] = "unhealthy"
        return status

stats_service = StatsService()