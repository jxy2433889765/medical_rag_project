# 🏥 Medical RAG API (医学专业知识问答系统)

基于 FastAPI + LangChain + ChromaDB + DeepSeek-R1 构建的工业级医学知识问答系统后端。

## 🌟 核心特性
- **防幻觉硬约束**：搭载严格的 ConstraintChecker，有效防止大模型在医疗领域的编造行为。
- **多轮会话管理**：原生支持 Session 级别对话记忆追踪。
- **智能数据资产**：提供完整的 PubMed 文献管理与召回透明化接口。
- **全链路监控**：内置埋点，支持问答耗时、成功率、组件健康度实时统计。

## ⚙️ 环境准备

1. **Python 环境**: 建议 Python 3.10+
2. **本地大模型引擎**: 需要预先安装 [Ollama](https://ollama.com/) 并下载 `deepseek-r1:8b` 模型。
   ```bash
   ollama run deepseek-r1:8b