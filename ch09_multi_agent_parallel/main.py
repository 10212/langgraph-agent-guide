"""
第9章：Multi-Agent 并行模式

使用 Send() API 实现 Fan-out/Fan-in 并行处理。
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from shared import get_llm
from typing import Annotated, TypedDict, List
import operator
from langgraph.graph import StateGraph, START, END
from langgraph.types import Send


# ========== 状态定义 (total=False 允许 Send 动态添加 topic) ==========

class OverallState(TypedDict, total=False):
    topics: List[str]
    summaries: Annotated[List[str], operator.add]
    final_report: str
    topic: str  # 由 Send 设置，每个并行实例独立拥有


# ========== 节点 ==========

def summarize_topic(state: OverallState) -> dict:
    """为单个主题生成摘要（并行执行）"""
    llm = get_llm()
    topic = state["topic"]
    summary = llm.invoke(f"为以下主题生成简短摘要：{topic}")
    print(f"  [并行] 主题「{topic}」摘要已生成")
    return {"summaries": [summary.content]}


def aggregate(state: OverallState) -> dict:
    """汇总所有摘要"""
    llm = get_llm()
    combined = "\n".join(f"- {s}" for s in state["summaries"])
    report = llm.invoke(f"汇总以下多个主题的摘要，生成一个综合报告：\n{combined}")
    print(f"  [汇总] 报告已生成")
    return {"final_report": report.content}


# ========== Send 分发函数 ==========

def fanout(state: OverallState) -> List[Send]:
    """将每个主题通过 Send 动态分发到并行节点"""
    return [Send("summarize_topic", {"topic": t}) for t in state["topics"]]


# ========== 构建图 ==========

builder = StateGraph(OverallState)
builder.add_node("summarize_topic", summarize_topic)
builder.add_node("aggregate", aggregate)

builder.add_conditional_edges(START, fanout, ["summarize_topic"])
builder.add_edge("summarize_topic", "aggregate")
builder.add_edge("aggregate", END)

graph = builder.compile()


# ========== 运行 ==========

if __name__ == "__main__":
    inputs = {
        "topics": ["人工智能", "机器学习", "深度学习"],
        "summaries": [],
    }

    print("开始并行处理 3 个主题...\n")
    result = graph.invoke(inputs)
    print("\n并行处理完成！")
    print(f"最终报告\n{result['final_report']}")
