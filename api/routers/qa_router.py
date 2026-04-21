import uuid
import time
from fastapi import APIRouter, Request
from fastapi.responses import StreamingResponse
from api.schemas.qa import QARequest, QAResponseData
from api.core.responses import ResponseModel
from api.core.exceptions import AppException, ErrorCode
from api.services.rag_service import rag_service
from api.core.logger import logger

router = APIRouter(prefix="/api/v1/qa", tags=["问答模块 (QA)"])

@router.post("/sync", response_model=ResponseModel[QAResponseData])
async def ask_question_sync(request: Request, body: QARequest):
    """
    同步问答接口 (阻塞等待大模型生成完毕后一次性返回)
    """
    req_id = str(uuid.uuid4())[:8] # 生成短请求 ID 用于日志追踪
    
    try:
        data = await rag_service.get_sync_answer(body, req_id)
        return ResponseModel(code=0, msg="success", data=data)
    except Exception as e:
        # 如果 RAG 报错，抛出我们定义好的业务异常
        raise AppException(code=ErrorCode.RAG_PIPELINE_ERROR, msg=f"问答生成失败: {str(e)}")

@router.post("/stream")
async def ask_question_stream(request: Request, body: QARequest):
    """
    流式问答接口 (SSE - Server Sent Events 逐字打印)
    """
    req_id = str(uuid.uuid4())[:8]
    
    # 返回 FastAPI 的 StreamingResponse
    return StreamingResponse(
        rag_service.get_stream_answer(body, req_id), 
        media_type="text/event-stream"
    )