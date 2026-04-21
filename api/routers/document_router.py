# api/routers/document_router.py
from fastapi import APIRouter, Query, Path
from api.schemas.document import DocumentIn
from api.services.document_service import document_service
from api.core.responses import ResponseModel, PaginatedResponseModel, PaginationMeta
from api.core.exceptions import AppException, ErrorCode

router = APIRouter(prefix="/api/v1/documents", tags=["文档管理"])

@router.get("/", response_model=PaginatedResponseModel[DocumentIn])
async def list_documents(
    page: int = Query(1, ge=1, description="当前页码"), 
    size: int = Query(10, ge=1, le=100, description="每页数量")
):
    """
    获取向量库中的文档资产列表（分页）
    """
    skip = (page - 1) * size
    docs, total = document_service.get_document_list(skip=skip, limit=size)
    
    meta = PaginationMeta(total=total, page=page, size=size)
    return PaginatedResponseModel(code=0, msg="success", data=docs, meta=meta)

@router.get("/{doc_id}", response_model=ResponseModel[DocumentIn])
async def get_document(doc_id: str = Path(..., description="向量库中的切片 ID")):
    """
    根据 ID 精确查询某篇特定文档的信息
    """
    doc = document_service.get_document_by_id(doc_id)
    if not doc:
        # 如果找不到，抛出我们之前定义的业务异常 DOC_NOT_FOUND
        raise AppException(code=ErrorCode.DOC_NOT_FOUND, msg=f"未找到对应文档: {doc_id}")
        
    return ResponseModel(code=0, msg="success", data=doc)