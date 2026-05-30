"""
第10章：Subgraph + MapReduce

演示如何将子图嵌入父图，结合 Map (并行处理) + Reduce (汇总结果) 模式。
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from shared import get_llm
from typing import Annotated, TypedDict, List
import operator
from langgraph.graph import StateGraph, START, END
from langgraph.types import Send


# ========== 子图状态 ==========

class DocState(TypedDict):
    doc: str
    summary: str


# ========== 子图：单个文档处理 ==========

def summarize_doc(state: DocState) -> dict:
    llm = get_llm()
    result = llm.invoke(f"摘要以下内容：{state['doc']}")
    return {"summary": result.content}

doc_builder = StateGraph(DocState)
doc_builder.add_node("summarize", summarize_doc)
doc_builder.add_edge(START, "summarize")
doc_builder.add_edge("summarize", END)
summarize_subgraph = doc_builder.compile()


# ========== 父图状态 ==========

class ParentState(TypedDict, total=False):
    docs: List[str]
    summaries: Annotated[List[str], operator.add]
    final_report: str
    doc: str          # 由 Send 传入，子图使用


# ========== 父图：将子图作为节点 ==========

# 注：这里的关键是将子图输出的 summary 转换为
# 父图的 summaries 列表。由于子图返回 DocState(含 doc+summary)，
# 并行实例会对 doc 写入冲突。解决方案：
# 1) 子图只作为一个扩展节点，不用 Send 并行
# 2) 或者用普通节点 + Send （如 ch09）
# 本章采用第一种方案：将子图嵌入父图作为连续处理节点

def process_with_subgraph(state: ParentState) -> dict:
    """使用子图处理每个文档，汇总摘要"""
    summaries = []
    for doc in state["docs"]:
        result = summarize_subgraph.invoke({"doc": doc})
        summaries.append(result["summary"])
    return {"summaries": summaries}


def aggregate(state: ParentState) -> dict:
    """Reduce: 汇总所有摘要"""
    combined = "\n".join(f"- {s}" for s in state["summaries"])
    report = get_llm().invoke(f"综合以下摘要，生成最终报告：\n{combined}")
    return {"final_report": report.content}


# ========== 构建父图 ==========

builder = StateGraph(ParentState)
builder.add_node("process_docs", process_with_subgraph)
builder.add_node("aggregate", aggregate)

builder.add_edge(START, "process_docs")
builder.add_edge("process_docs", "aggregate")
builder.add_edge("aggregate", END)

graph = builder.compile()


# ========== 运行 ==========

if __name__ == "__main__":
    docs = [
        "Python 是一种高级、解释型、通用的编程语言。它的设计哲学强调代码可读性，使用显式缩进来组织代码块。Python 拥有庞大的标准库和第三方包生态，广泛应用于 Web 开发、数据科学、人工智能等领域。",
        "LangGraph 是一个构建有状态、多步骤 LLM 应用的 Python 框架。它通过图结构来组织控制流和状态管理，支持条件路由、Tool Calling、Human-in-the-Loop 等高级功能。",
        "机器学习是人工智能的核心分支，让计算机从数据中自动学习模式。常见方法包括监督学习、非监督学习和强化学习，广泛应用于推荐系统、图像识别、自然语言处理等场景。"
    ]

    print("=== 子图 MapReduce 演示 ===\n")
    print(f"输入 {len(docs)} 个文档")
    for i, d in enumerate(docs, 1):
        print(f"  文档{i}: {d[:40]}...")

    result = graph.invoke({"docs": docs, "summaries": []})
    print(f"\n最终报告\n{result['final_report']}")
