from typing import Generic, TypeVar, Optional, Any, List
from pydantic import BaseModel, Field

# 定义泛型 T，用于包裹任意类型的 data
T = TypeVar("T")

class ResponseModel(BaseModel, Generic[T]):
    """全局统一响应模型"""
    code: int = Field(default=0, description="状态码，0表示成功，非0表示具体的错误码")
    msg: str = Field(default="success", description="提示信息")
    data: Optional[T] = Field(default=None, description="具体的返回数据")

class PaginationMeta(BaseModel):
    """分页元数据"""
    total: int = Field(..., description="总记录数")
    page: int = Field(..., description="当前页码")
    size: int = Field(..., description="每页大小")

class PaginatedResponseModel(ResponseModel, Generic[T]):
    """全局统一分页响应模型"""
    meta: PaginationMeta = Field(..., description="分页信息")
    # 分页的 data 通常是一个列表
    data: Optional[List[T]] = Field(default=None, description="分页数据列表")