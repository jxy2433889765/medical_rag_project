from enum import Enum
from fastapi import Request
from fastapi.responses import JSONResponse
from .responses import ResponseModel
from .logger import logger

class ErrorCode(int, Enum):
    """业务错误码枚举"""
    SUCCESS = 0
    PARAM_ERROR = 1001          # 参数错误
    AUTH_FAILED = 2001          # 认证/鉴权失败
    DOC_NOT_FOUND = 3001        # 文档或资源不存在
    MODEL_CALL_FAILED = 4001    # 大模型调用失败
    RAG_PIPELINE_ERROR = 4002   # RAG 检索/生成全链路内部错误
    SYSTEM_ERROR = 5000         # 未知系统异常

class AppException(Exception):
    """自定义全局业务异常类"""
    def __init__(self, code: ErrorCode, msg: str = None):
        self.code = code
        # 如果没有传入自定义 msg，则使用枚举的名字兜底
        self.msg = msg or code.name
        super().__init__(self.msg)

async def app_exception_handler(request: Request, exc: AppException):
    """捕获自定义业务异常 (AppException)"""
    logger.warning(f"业务异常拦截 | Path: {request.url.path} | Code: {exc.code} | Msg: {exc.msg}")
    
    # 返回统一的 ResponseModel 格式，HTTP 状态码保持 200，靠业务 code 区分
    response_data = ResponseModel(code=exc.code.value, msg=exc.msg, data=None)
    return JSONResponse(status_code=200, content=response_data.model_dump())

async def global_exception_handler(request: Request, exc: Exception):
    """捕获未预料到的系统级崩溃 (兜底)"""
    logger.error(f"系统未捕获异常 | Path: {request.url.path} | Error: {str(exc)}", exc_info=True)
    
    response_data = ResponseModel(
        code=ErrorCode.SYSTEM_ERROR.value, 
        msg="服务器内部遇到小问题，请稍后重试", 
        data=None
    )
    # 系统崩溃通常返回 500
    return JSONResponse(status_code=500, content=response_data.model_dump())