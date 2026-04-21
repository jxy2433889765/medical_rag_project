# api/services/rag_service.py
import time
import uuid
import asyncio
import chromadb
from typing import AsyncGenerator
from langchain_huggingface import HuggingFaceEmbeddings

from api.core.logger import logger
from api.schemas.qa import QARequest, QAResponseData

# 导入刚建好的核心引擎池
from api.core.rag_engine import (
    RobustContextAssembler, 
    LLMGenerator, 
    RobustMedicalGenerationPipeline, 
    ROBUST_MEDICAL_PROMPTS
)

# ⭐ 重点新增：导入刚刚创建的两个服务单例
from api.services.session_service import session_service
from api.services.stats_service import stats_service

class RAGService:
    def __init__(self):
        logger.info("初始化真实 RAG 服务层...")
        
        # 1. 挂载真实向量数据库
        logger.info("连接 ChromaDB 向量数据库...")
        self.chroma_client = chromadb.PersistentClient(path="./vector_db")
        self.collection = self.chroma_client.get_collection(name="medical_knowledge_base")
        
        # 2. 挂载真实 Embeddings 模型
        logger.info("加载 Jina 向量模型...")
        self.embedding_model = HuggingFaceEmbeddings(
            model_name="jinaai/jina-embeddings-v2-small-en",
            model_kwargs={"device": "cpu", "trust_remote_code": True}, 
            encode_kwargs={"normalize_embeddings": True}
        )
        
        # 3. 挂载真实流水线
        logger.info("组装 DeepSeek 引擎...")
        self.assembler = RobustContextAssembler(max_tokens=2000)
        self.llm_gen = LLMGenerator(model_name="deepseek-r1:8b", timeout=600)
        self.pipeline = RobustMedicalGenerationPipeline(
            context_assembler=self.assembler,
            llm_generator=self.llm_gen,
            medical_prompts=ROBUST_MEDICAL_PROMPTS,
            max_retries=2
        )
        
        logger.info("✅ RAG 核心引擎全部挂载完毕！")

    def _retrieve_docs(self, query: str, top_k: int) -> list:
        """内部方法：执行向量检索"""
        query_vec = self.embedding_model.embed_query(query)
        results = self.collection.query(query_embeddings=[query_vec], n_results=top_k)
        
        retrieved_docs = []
        if results['ids']:
            for i, doc_id in enumerate(results['ids'][0]):
                retrieved_docs.append({
                    'id': doc_id,
                    'content': results['documents'][0][i],
                    'final_score': 1 - results['distances'][0][i],
                    'metadata': results['metadatas'][0][i]
                })
        return retrieved_docs

    async def get_sync_answer(self, req: QARequest, req_id: str) -> QAResponseData:
        """处理同步问答请求 (真实推理版 + 埋点拦截)"""
        start_time = time.time()
        success = False # 用于标记本次请求是否成功
        
        # ⭐ 核心逻辑 1：会话初始化
        # 如果请求没有携带 session_id，则自动创建一个新会话
        session_id = req.session_id
        if not session_id:
            session_id = session_service.create_session()
        
        logger.info(f"[{req_id}] 开始处理请求 | Session: {session_id} | Query: {req.query}")

        try:
            # ⭐ 核心逻辑 2：将用户的提问写入会话历史
            session_service.add_message(session_id, "user", req.query)

            # 1. 真实检索
            logger.info(f"[{req_id}] 正在检索本地文献库...")
            retrieved_docs = self._retrieve_docs(req.query, top_k=req.top_k)
            
            # 2. 真实生成
            logger.info(f"[{req_id}] 召回 {len(retrieved_docs)} 篇文献，送入大模型思考...")
            result = await asyncio.to_thread(
                self.pipeline.run, 
                req.query, 
                retrieved_docs, 
                req.enable_eval, 
                req.enable_review
            )

            # ⭐ 核心逻辑 3：将大模型的回答写入会话历史
            session_service.add_message(session_id, "assistant", result["answer"])

            cost_time = round(time.time() - start_time, 2)
            logger.info(f"[{req_id}] 🧠 大模型回答完毕 | 总耗时: {cost_time}s")
            
            success = True # 运行到这里说明没有抛出异常，标记为成功

            return QAResponseData(
                session_id=session_id,
                answer=result["answer"],
                sources=result["sources"],
                metrics=result.get("generation_metrics", {})
            )

        except Exception as e:
            logger.error(f"[{req_id}] RAG 引擎执行异常: {str(e)}", exc_info=True)
            raise e
            
        finally:
            # ⭐ 核心逻辑 4：不论成功还是失败，都在 finally 中执行埋点统计
            latency = time.time() - start_time
            stats_service.record_request(latency, success)

    async def get_stream_answer(self, req: QARequest, req_id: str) -> AsyncGenerator[str, None]:
        """(当前维持占位符，流式的大模型接入下周再做)"""
        yield "data: 正在开发真实的流式输出引擎...\n\n"
        yield "data: [DONE]\n\n"

# 实例化单例服务
rag_service = RAGService()