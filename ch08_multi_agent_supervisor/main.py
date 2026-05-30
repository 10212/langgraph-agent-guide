"""
第8章：多 Agent Supervisor
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from shared import get_llm
from typing import Annotated, TypedDict, List
import operator
from langchain_core.messages import AIMessage
from langgraph.graph import StateGraph, START, END


# 定义状态
class AgentState(TypedDict):
    messages: Annotated[List[AIMessage], operator.add]
    next_worker: str  # supervisor 决定的下一个 worker


# Worker 节点
def math_worker(state: AgentState) -> AgentState:
    """数学计算 worker"""
    llm = get_llm()
    response = llm.invoke(state["messages"][-1].content)
    return {"messages": [AIMessage(content=response.content)], "next_worker": "supervisor"}


def translate_worker(state: AgentState) -> AgentState:
    """翻译 worker"""
    llm = get_llm()
    response = llm.invoke(state["messages"][-1].content)
    return {"messages": [AIMessage(content=response.content)], "next_worker": "supervisor"}


def code_worker(state: AgentState) -> AgentState:
    """代码生成 worker"""
    llm = get_llm()
    response = llm.invoke(state["messages"][-1].content)
    return {"messages": [AIMessage(content=response.content)], "next_worker": "supervisor"}


# Supervisor 节点
def supervisor(state: AgentState) -> AgentState:
    """Supervisor：分析消息，决定路由到哪个 worker"""
    messages = state["messages"]

    # 如果已经有 worker 返回的消息，直接结束路由
    if len(messages) > 1:
        return {"next_worker": "none"}

    # 首次路由：根据消息内容判断
    last_content = messages[-1].content
    msg_lower = last_content.lower()
    if any(kw in msg_lower for kw in ["翻译", "translate", "english", "中文"]):
        return {"next_worker": "translate_worker"}
    if any(kw in msg_lower for kw in ["生成", "代码", "python", "函数", "编写", "实现"]):
        return {"next_worker": "code_worker"}
    if any(kw in msg_lower for kw in ["计算", "加减乘除", "+", "-", "*", "/", "等于"]):
        return {"next_worker": "math_worker"}

    # 无法用规则判断时，调用 LLM 分析
    llm = get_llm()
    from langchain_core.messages import SystemMessage, HumanMessage
    analysis = llm.invoke([
        SystemMessage(content="Classify the message into one word: math, translate, code, or none."),
        HumanMessage(content=f"Message: {last_content}")
    ])

    worker_type = analysis.content.strip().lower().rstrip(" .")
    if worker_type == "math":
        return {"next_worker": "math_worker"}
    elif worker_type == "translate":
        return {"next_worker": "translate_worker"}
    elif worker_type == "code":
        return {"next_worker": "code_worker"}
    else:
        return {"next_worker": "none"}


# Router 函数
def router(state: AgentState) -> str:
    """根据 supervisor 的决定路由到相应节点"""
    next_worker = state["next_worker"]
    if next_worker == "none":
        return "none"
    return next_worker


# 构建图
graph = StateGraph(AgentState)
graph.add_node("supervisor", supervisor)
graph.add_node("math_worker", math_worker)
graph.add_node("translate_worker", translate_worker)
graph.add_node("code_worker", code_worker)

graph.add_edge(START, "supervisor")
graph.add_conditional_edges("supervisor", router, {
    "math_worker": "math_worker",
    "translate_worker": "translate_worker",
    "code_worker": "code_worker",
    "none": END
})

# 各 worker 执行完后回到 supervisor
for worker in ["math_worker", "translate_worker", "code_worker"]:
    graph.add_edge(worker, "supervisor")

graph = graph.compile()


if __name__ == "__main__":
    # 测试 3 种不同请求
    test_cases = [
        "计算 15 * 3 + 7 的结果",
        "将 'Hello, world!' 翻译成中文",
        "生成一个 Python 函数，计算斐波纳契数列"
    ]

    for i, test in enumerate(test_cases, 1):
        print(f"\n测试 {i}: {test}")
        print("-" * 50)

        inputs = {
            "messages": [AIMessage(content=test)],
            "next_worker": "supervisor"
        }

        for event in graph.stream(inputs):
            for key, value in event.items():
                if key != "supervisor":
                    print(f"{key}: {value['messages'][-1].content}")
