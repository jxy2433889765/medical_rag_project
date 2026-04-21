# api/services/document_service.py
import chromadb
from typing import List, Tuple, Optional
from api.schemas.document import DocumentIn
from api.core.logger import logger

class DocumentService:
    def __init__(self):
        logger.info("初始化文档资产管理服务...")
        self.chroma_client = chromadb.PersistentClient(path="./vector_db")
        self.collection = self.chroma_client.get_collection(name="medical_knowledge_base")

    def get_document_by_id(self, doc_id: str) -> Optional[DocumentIn]:
        """按 ID 查询单篇文档"""
        try:
            # ChromaDB 按 ID 精确查询
            res = self.collection.get(ids=[doc_id])
            if not res['ids']:
                return None
                
            meta = res['metadatas'][0]
            # 如果元数据里没有这些字段，做优雅的兼容处理
            return DocumentIn(
                doc_id=doc_id,
                title=meta.get("title", "无标题"),
                abstract=meta.get("abstract", res['documents'][0][:300] + "..."), # 没摘要就截取正文
                journal=meta.get("journal", "未知"),
                pub_date=meta.get("pub_date", ""),
                source=meta.get("source", "ChromaDB")
            )
        except Exception as e:
            logger.error(f"获取文档 {doc_id} 失败: {e}")
            return None

    def get_document_list(self, skip: int = 0, limit: int = 10) -> Tuple[List[DocumentIn], int]:
        """分页获取文档列表"""
        try:
            # offset 和 limit 实现分页
            res = self.collection.get(limit=limit, offset=skip)
            total_count = self.collection.count()
            
            docs = []
            for i in range(len(res['ids'])):
                meta = res['metadatas'][i]
                docs.append(DocumentIn(
                    doc_id=res['ids'][i],
                    title=meta.get("title", "无标题"),
                    abstract=meta.get("abstract", res['documents'][i][:150] + "..."), 
                    journal=meta.get("journal", "未知"),
                    pub_date=meta.get("pub_date", ""),
                    source=meta.get("source", "ChromaDB")
                ))
            return docs, total_count
        except Exception as e:
            logger.error(f"获取文档列表失败: {e}")
            return [], 0

# 实例化单例
document_service = DocumentService()