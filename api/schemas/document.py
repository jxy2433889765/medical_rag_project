# api/schemas/document.py
from pydantic import BaseModel, Field
from typing import Optional

class DocumentIn(BaseModel):
    """文档实体模型"""
    doc_id: str = Field(..., description="文档在向量库中的唯一切片 ID")
    title: str = Field(default="未知标题", description="文献标题")
    abstract: str = Field(default="", description="文献摘要或文本内容")
    journal: str = Field(default="未知期刊", description="发表期刊")
    pub_date: str = Field(default="未知日期", description="发布日期")
    source: str = Field(default="", description="来源出处")