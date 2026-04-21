# api/core/rag_engine.py
import re
import time
import json
import requests
from typing import List, Dict, Any
from dataclasses import dataclass
from .logger import logger

# 1. 基础数据结构
@dataclass
class DocumentChunk:
    text: str
    metadata: Dict[str, Any]
    relevance_score: float
    source: str
    chunk_id: str

@dataclass
class PromptStage:
    name: str
    system_prompt: str
    user_prompt_template: str
    temperature: float
    max_tokens: int

# 2. 提示词库 (含格式约束)
ROBUST_MEDICAL_PROMPTS: Dict[str, PromptStage] = {
    "evidence_evaluator": PromptStage("评估器", "你是一位医学评估专家。只输出YES或NO。", "问题：{query}\n证据：{context}\n是否能回答：", 0.1, 150),
    "answer_generator": PromptStage(
        "生成器", 
        "你是一位严谨的临床医生。必须遵循以下约束：\n1. 若无法从文献中找到答案，必须回复“根据现有文献无法回答此问题”。\n2. 严禁编造数据。\n3. 引用文献时必须在句末标注对应的编号，格式为 [文献X]（如 [文献1]）。\n4. 输出必须包含三个 Markdown 标题：“## 核心答案”、“## 证据总结”、“## 参考文献”。", 
        "问题：{query}\n证据：{context}\n回答：", 0.3, 2048),
    "critical_reviewer": PromptStage("审查器", "你是审查专家。如果没问题回复PASS，否则给出修改建议。", "证据：{context}\n初稿：{draft_answer}\n审查：", 0.1, 400),
    "final_assembler": PromptStage("组装器", "你是医学传播专家。综合信息输出最终回复。", "草稿：{draft_answer}\n审查：{review_feedback}\n最终：", 0.4, 2048)
}

# 3. 强约束校验器
class ConstraintChecker:
    def __init__(self):
        self.refusal_phrase = "根据现有文献无法回答此问题"
        self.term_dict = {"MDS": "骨髓增生异常综合征", "MI": "心肌梗死", "LC-MS/MS": "液相色谱-串联质谱", "PLR": "血小板淋巴细胞比值"}

    def validate(self, text: str, max_doc_id: int) -> List[str]:
        errors = []
        if self.refusal_phrase in text: return errors
        
        required_sections = ["## 核心答案", "## 证据总结", "## 参考文献"]
        for section in required_sections:
            if section not in text: errors.append(f"缺少必选章节标题: {section}")
                
        citations = re.findall(r'\[文献(\d+)\]', text)
        if not citations:
            errors.append("回答缺少对文献的引用标注。必须在正文中使用 [文献X] 标注数据来源。")
        else:
            for cit in citations:
                if int(cit) > max_doc_id or int(cit) < 1:
                    errors.append(f"存在无效/捏造的引用编号: [文献{cit}]。当前文献仅有 {max_doc_id} 篇。")
        return errors

# 4. 上下文组装器
class RobustContextAssembler:
    def __init__(self, max_tokens: int = 4000):
        self.max_tokens = max_tokens
    
    def estimate_tokens(self, text: str) -> int:
        return int(len(text) / 2.5)

    def assemble(self, retrieved_docs: List[Dict]) -> Dict[str, Any]:
        selected_chunks = []
        final_context_parts = []
        for idx, doc in enumerate(retrieved_docs):
            chunk = DocumentChunk(
                text=doc.get('content', ''), metadata=doc.get('metadata', {}),
                relevance_score=doc.get('final_score', 0.0), source=doc.get('metadata', {}).get('source', 'unknown'),
                chunk_id=doc.get('id', 'unknown')
            )
            selected_chunks.append(chunk)
            final_context_parts.append(f"[文献{idx+1}] (Source: {chunk.source}):\n{chunk.text}\n\n")
            
        final_context = "".join(final_context_parts)
        return {
            "context_text": final_context,
            "metadata": {"estimated_tokens": self.estimate_tokens(final_context)},
            "selected_chunks": selected_chunks
        }

# 5. LLM 生成引擎
class LLMGenerator:
    def __init__(self, model_name: str = "deepseek-r1:8b", base_url: str = "http://localhost:11434", timeout: int = 600):
        self.model_name = model_name
        self.base_url = base_url
        self.timeout = timeout

    def generate(self, prompt: str, system_prompt: str = "", temperature: float = 0.3, max_tokens: int = 2048):
        payload = {
            "model": self.model_name,
            "prompt": prompt,
            "stream": False,
            "options": {"temperature": temperature, "num_predict": max_tokens, "num_ctx": 4096}
        }
        if system_prompt: payload["system"] = system_prompt
        try:
            start_time = time.time()
            response = requests.post(f"{self.base_url}/api/generate", json=payload, timeout=self.timeout)
            response.raise_for_status()
            result_text = response.json().get("response", "")
            cost_time = time.time() - start_time
            # 剥离 <think> 标签
            clean_text = re.sub(r'<think>.*?</think>', '', result_text, flags=re.DOTALL).strip()
            clean_text = re.sub(r'<think>.*', '', clean_text, flags=re.DOTALL).strip()
            if not clean_text: clean_text = result_text
            return clean_text, cost_time, clean_text
        except Exception as e:
            logger.error(f"LLM 调用错误: {e}")
            return f"错误: {e}", 0, ""

# 6. 带重试机制的最终流水线
class RobustMedicalGenerationPipeline:
    def __init__(self, context_assembler, llm_generator, medical_prompts, max_retries=2):
        self.assembler = context_assembler
        self.llm = llm_generator
        self.prompts = medical_prompts
        self.checker = ConstraintChecker()
        self.max_retries = max_retries
        self.disclaimer = "\n\n---\n**免责声明**：本回复由 AI 生成，仅供医学专业交流参考，不构成临床诊疗建议。"

    def _format_sources(self, selected_chunks: List) -> List[Dict]:
        return [{"evidence_id": f"[文献{i+1}]", "source_title": c.source, "chunk_id": c.chunk_id} for i, c in enumerate(selected_chunks)]

    def run(self, query: str, retrieved_docs: List[Dict], enable_eval: bool = False, enable_review: bool = False) -> Dict[str, Any]:
        pipeline_start_time = time.time()
        
        context_result = self.assembler.assemble(retrieved_docs=retrieved_docs)
        context_text = context_result["context_text"]
        max_doc_id = len(retrieved_docs)
        
        draft_stage = self.prompts["answer_generator"]
        base_prompt = draft_stage.user_prompt_template.format(query=query, context=context_text)
        
        attempt = 0
        final_ans = ""
        correction_history = []
        
        while attempt <= self.max_retries:
            current_prompt = base_prompt
            if attempt > 0:
                logger.warning(f"触发自我修正 (第 {attempt} 次重试)... 纠正错误: {correction_history[-1]}")
                current_prompt += f"\n\n【系统警告】：你的上一次回答存在以下严重违规：\n{correction_history[-1]}\n请立即修正上述问题，严格遵循格式！"
                
            draft_ans, _, _ = self.llm.generate(current_prompt, draft_stage.system_prompt, draft_stage.temperature, draft_stage.max_tokens)
            
            errors = self.checker.validate(draft_ans, max_doc_id)
            if not errors:
                final_ans = draft_ans
                break 
                
            correction_history.append("; ".join(errors))
            final_ans = draft_ans 
            attempt += 1

        final_ans += self.disclaimer

        return {
            "query": query,
            "answer": final_ans,
            "sources": self._format_sources(context_result["selected_chunks"]),
            "generation_metrics": {"total_time_seconds": round(time.time() - pipeline_start_time, 2)}
        }