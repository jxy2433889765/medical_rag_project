# 🏥 Medical RAG API (医学专业知识问答系统)

![Python](https://img.shields.io/badge/Python-3.10%+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-00a393.svg)
![LangChain](https://img.shields.io/badge/LangChain-0.1.0+-green.svg)
![ChromaDB](https://img.shields.io/badge/ChromaDB-Local-orange.svg)
![DeepSeek](https://img.shields.io/badge/LLM-DeepSeek_R1-blueviolet.svg)

> 本项目为基于工业级标准的**医学专业知识检索增强生成（RAG）系统**后端接口。系统基于本地知识库深度结合大模型，实现了高约束、零幻觉的医疗辅助问答，并提供完善的会话状态管理与全链路运营监控。

---

## 🌟 核心特性 (Core Features)

* **🛡️ 防幻觉硬约束 (Anti-Hallucination)**：搭载严苛的 `ConstraintChecker` 机制。当检索上下文不匹配时，系统会果断触发“拒绝回答”保护机制，并内置 `max_retries=2` 的格式自我纠错闭环，坚守医疗场景“宁死不瞎编”的底线。
* **💬 多轮会话管理 (Session Management)**：打破 API 无状态限制，基于轻量级内存/数据库管理 Session，自动追踪用户的提问与大模型的回答流。
* **📚 智能数据资产 (Document API)**：将底层的 ChromaDB 黑盒转化为前端透明的白盒数据，提供基于 `doc_id` 的精准查询与文献分页列表接口。
* **📊 全链路监控 (Runtime Stats)**：内置 API 埋点拦截器，实时统计大模型推理耗时 (Latency)、请求成功率、文档增量以及各大底层组件（LLM、向量库）的实时健康度。
* **⚙️ 生产级工程规范**：全面采用 `.env` 环境变量解耦配置，利用 Pydantic 进行严苛的入参/出参校验，并实现全局统一的 `ResponseModel` 与 `ErrorCode` 异常拦截。

---

## 🏗️ 技术架构体系 (Tech Stack)

* **Web 框架**: `FastAPI` (全异步高性能) + `Uvicorn`
* **向量检索**: `ChromaDB` (本地持久化) + `jina-embeddings-v2-small-en` (轻量级高精度)
* **大模型推理**: `Ollama` 驱动本地 `deepseek-r1:8b` (深度思考模型)
* **RAG 编排**: `LangChain` (数据分块与加载) + 自研 `RobustContextAssembler` (智能上下文组装)
* **自动化测试**: `pytest` + `FastAPI TestClient`

---

## 📂 核心目录结构 (Project Structure)

```text
📦 MEDICAL_RAG_PROJECT
 ┣ 📂 api/                   # FastAPI 后端根目录
 ┃ ┣ 📂 core/                # 底层基建 (配置, 引擎, 异常, 日志, 响应体)
 ┃ ┣ 📂 routers/             # API 路由控制器 (QA, Session, Docs, Stats)
 ┃ ┣ 📂 schemas/             # Pydantic 数据验证模型
 ┃ ┣ 📂 services/            # 核心业务逻辑层
 ┃ ┣ 📂 tests/               # 自动化单元测试脚本
 ┃ ┗ 📜 main.py              # 服务入口与中枢
 ┣ 📂 vector_db/             # ChromaDB 向量数据库持久化文件
 ┣ 📜 .env                   # 环境变量配置文件
 ┣ 📜 requirements.txt       # Python 依赖清单
 ┗ 📜 README.md              # 项目说明书