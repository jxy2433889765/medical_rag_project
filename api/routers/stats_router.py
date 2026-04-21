from fastapi import APIRouter
from api.services.stats_service import stats_service
from api.services.rag_service import rag_service
from api.core.responses import ResponseModel

router = APIRouter(prefix="/api/v1/stats", tags=["运营统计"])

@router.get("/", response_model=ResponseModel)
async def get_runtime_stats():
    data = stats_service.get_metrics(rag_service)
    return ResponseModel(data=data)