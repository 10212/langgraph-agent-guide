"""
第12章：RAG Agent

演示检索增强生成（RAG）：
1. 从本地 txt 文件加载文档 → 简单切分
2. 构建 FAISS 向量索引（不可用时降级为关键词匹配）
3. 将检索封装为 @tool，Agent 自主决定何时检索
4. 问答 + 引用来源
"""

import sys
from pathlib import Path
import warnings
from langgraph.warnings import LangGraphDeprecationWarning
warnings.filterwarnings("ignore", category=LangGraphDeprecationWarning)

# 将项目根目录加入 sys.path，以便导入 shared 模块
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from langchain_core.messages import HumanMessage
from langchain_core.tools import tool
from langgraph.prebuilt import create_react_agent
from shared import get_llm


# ── 文档加载与切分 ────────────────────────────────────

def load_documents(docs_dir: str) -> list[str]:
    """从指定目录加载所有 .txt 文件，返回原始文本列表。"""
    docs_path = Path(docs_dir)
    texts = []
    for txt_file in sorted(docs_path.glob("*.txt")):
        content = txt_file.read_text(encoding="utf-8").strip()
        if content:
            texts.append(content)
    return texts


def split_text(text: str, chunk_size: int = 200) -> list[str]:
    """
    按段落/固定长度切分文本。

    优先按空行分段；如果单段超长，再按 chunk_size 切分。
    """
    # 按空行分段
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]

    chunks = []
    for para in paragraphs:
        # 短段落直接保留
        if len(para) <= chunk_size:
            chunks.append(para)
        else:
            # 长段落按固定长度切分
            for i in range(0, len(para), chunk_size):
                chunk = para[i : i + chunk_size].strip()
                if chunk:
                    chunks.append(chunk)
    return chunks


# ── 向量索引构建 ──────────────────────────────────────

def build_faiss_index(chunks: list[str], source_name: str):
    """
    尝试构建 FAISS 向量索引。

    返回 (index, "FAISS 向量检索") 或 None（如果 faiss 不可用）。
    """
    try:
        from langchain_community.vectorstores import FAISS
        from langchain_openai import OpenAIEmbeddings

        embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
        # 为每个片段附加来源元数据
        metadatas = [{"source": source_name, "chunk": i} for i in range(len(chunks))]
        index = FAISS.from_texts(chunks, embeddings, metadatas=metadatas)
        return index, "FAISS 向量检索"
    except Exception:
        # faiss-cpu 未安装或 Embedding 不可用
        return None


class KeywordRetriever:
    """简单关键词匹配检索，作为 FAISS 不可用时的降级方案。"""

    def __init__(self, chunks: list[str], metadatas: list[dict]):
        self.chunks = chunks
        self.metadatas = metadatas

    def search(self, query: str, k: int = 3) -> list[dict]:
        """基于关键词重叠度检索最相关的文档片段。"""
        query_chars = set(query)
        scored = []
        for i, chunk in enumerate(self.chunks):
            chunk_chars = set(chunk)
            overlap = len(query_chars & chunk_chars)
            scored.append((overlap, i, chunk))

        scored.sort(key=lambda x: x[0], reverse=True)
        results = []
        for _, idx, chunk in scored[:k]:
            results.append({
                "content": chunk,
                "metadata": self.metadatas[idx],
            })
        return results


# ── 全局检索器（在 main 中初始化）─────────────────────

_retriever = None  # FAISS index 或 KeywordRetriever
_retriever_type = ""


@tool
def retrieve(query: str) -> str:
    """从知识库中检索与查询相关的文档片段。当你需要了解 LangGraph 相关知识时使用此工具。"""
    if _retriever is None:
        return "知识库未初始化。"

    if _retriever_type == "FAISS 向量检索":
        docs = _retriever.similarity_search(query, k=3)
        results = []
        for doc in docs:
            source = doc.metadata.get("source", "unknown")
            chunk_idx = doc.metadata.get("chunk", "?")
            results.append(f"[{source} 片段 {chunk_idx}]\n{doc.page_content}")
    else:
        hits = _retriever.search(query, k=3)
        results = []
        for hit in hits:
            source = hit["metadata"].get("source", "unknown")
            chunk_idx = hit["metadata"].get("chunk", "?")
            results.append(f"[{source} 片段 {chunk_idx}]\n{hit['content']}")

    if not results:
        return "未找到相关文档。"

    return "\n\n---\n\n".join(results)


# ── 主程序 ────────────────────────────────────────────

def main():
    global _retriever, _retriever_type

    print("=== 第12章：RAG Agent ===\n")

    # 1. 加载文档
    docs_dir = Path(__file__).resolve().parent / "sample_docs"
    raw_texts = load_documents(str(docs_dir))
    print(f"加载文档: {len(raw_texts)} 个文件")

    # 2. 切分文档
    all_chunks = []
    all_metadatas = []
    for i, text in enumerate(raw_texts):
        source_name = f"doc_{i}.txt"
        # 尝试获取实际文件名
        txt_files = sorted(Path(docs_dir).glob("*.txt"))
        if i < len(txt_files):
            source_name = txt_files[i].name

        chunks = split_text(text, chunk_size=200)
        for j, chunk in enumerate(chunks):
            all_chunks.append(chunk)
            all_metadatas.append({"source": source_name, "chunk": j})

    print(f"文档片段数: {len(all_chunks)}")

    # 3. 构建检索索引
    faiss_result = build_faiss_index(all_chunks, "langgraph_intro.txt")
    if faiss_result is not None:
        _retriever, _retriever_type = faiss_result
    else:
        _retriever = KeywordRetriever(all_chunks, all_metadatas)
        _retriever_type = "关键词匹配（降级模式）"

    print(f"检索方式: {_retriever_type}\n")

    # 4. 构建 ReAct Agent
    llm = get_llm()
    tools = [retrieve]
    graph = create_react_agent(llm, tools)

    # 5. 测试问题
    questions = [
        "LangGraph 的核心概念有哪些？",   # 需要检索
        "1 + 1 等于几？",                   # 可以直接回答
    ]

    for i, question in enumerate(questions, 1):
        need_retrieve = "LangGraph" in question or "核心" in question
        label = "需要检索" if need_retrieve else "直接回答"
        print(f"━━━ 问题 {i}：{label} ━━━")
        print(f"问题: {question}\n")

        result = graph.invoke({"messages": [HumanMessage(content=question)]})
        answer = result["messages"][-1].content
        print(f"Agent 回答:\n{answer}\n")


if __name__ == "__main__":
    main()
