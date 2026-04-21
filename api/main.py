from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.routers import qa_router, session_router, stats_router
from api.core.responses import ResponseModel
from api.core.exceptions import AppException, app_exception_handler, global_exception_handler
from api.core.logger import logger
from api.routers import qa_router, session_router, stats_router, document_router

# ⭐⭐⭐ 重点1：确保导入了 qa_router
from api.routers import qa_router 

app = FastAPI(
    title="Medical RAG API",
    description="百度实习项目：医学专业知识问答系统后端接口",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_exception_handler(AppException, app_exception_handler)
app.add_exception_handler(Exception, global_exception_handler)

@app.get("/health", response_model=ResponseModel[str], tags=["System"])
async def health_check():
    logger.info("健康检查接口被调用")
    return ResponseModel(code=0, msg="success", data="System is up and running.")

# ⭐⭐⭐ 重点2：确保把 router 注册到了 app 上！
app.include_router(qa_router.router)
app.include_router(session_router.router) # 新增
app.include_router(stats_router.router)
app.include_router(document_router.router)   # 新增

if __name__ == "__main__":
    import uvicorn
    logger.info("🚀 正在启动 Medical RAG FastAPI 服务...")
    uvicorn.run("api.main:app", host="0.0.0.0", port=8000, reload=True)