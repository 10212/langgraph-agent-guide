"""
第3章：条件路由

根据用户意图路由到不同处理器：
- chat_handler：闲聊
- math_handler：数学计算（直接计算，不调用 LLM）
- search_handler：模拟搜索

使用 LLM 做意图分类（让 LLM 回复 "chat"/"math"/"search"）。
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from typing import Annotated, TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from shared import get_llm


class RouterState(TypedDict):
    """路由状态：包含消息列表和识别出的意图"""
    messages: Annotated[list, add_messages]
    intent: str


def router(state: RouterState) -> dict:
    """
    路由节点：调用 LLM 识别用户意图。

    让 LLM 在 chat/math/search 三个类别中选择一个，
    结果存入 state.intent，供条件边使用。
    """
    llm = get_llm()

    # 构造意图识别的提示
    system_prompt = SystemMessage(content=(
        "你是一个意图分类器。根据用户的最后一条消息，判断其意图属于以下哪一类：\n"
        "- chat：闲聊、问候、日常对话\n"
        "- math：数学计算、数值运算\n"
        "- search：搜索信息、查找资料\n\n"
        "只回复一个词：chat、math 或 search，不要回复其他内容。"
    ))

    # 取用户最后一条消息
    last_user_msg = state["messages"][-1]

    response = llm.invoke([system_prompt, last_user_msg])
    intent = response.content.strip().lower()

    # 确保意图在合法范围内
    valid_intents = ["chat", "math", "search"]
    if intent not in valid_intents:
        intent = "chat"  # 默认路由到闲聊

    print(f"意图: {intent}")
    return {"intent": intent}


def chat_handler(state: RouterState) -> dict:
    """闲聊处理器：调用 LLM 进行日常对话"""
    llm = get_llm()
    response = llm.invoke(state["messages"])
    return {"messages": [AIMessage(content=f"[闲聊回复] {response.content}")]}


def math_handler(state: RouterState) -> dict:
    """
    数学处理器：提取算式并直接计算。
    演示非 LLM 节点——纯 Python 逻辑处理。
    """
    import re

    last_msg = state["messages"][-1].content

    # 尝试提取简单的加法表达式
    match = re.search(r"(\d+)\s*\+\s*(\d+)", last_msg)
    if match:
        a, b = int(match.group(1)), int(match.group(2))
        result = a + b
        return {"messages": [AIMessage(content=f"计算结果: {a} + {b} = {result}")]}

    return {"messages": [AIMessage(content="抱歉，我只能处理简单的加法运算，例如: 123 + 456")]}


def search_handler(state: RouterState) -> dict:
    """搜索处理器：模拟搜索返回结果"""
    last_msg = state["messages"][-1].content
    # 模拟搜索结果（实际项目中会调用搜索 API）
    return {"messages": [AIMessage(content=f"[模拟搜索] 关于「{last_msg}」的搜索结果：\n- 结果1：这是第一条相关结果\n- 结果2：这是第二条相关结果")]}


def route_intent(state: RouterState) -> str:
    """条件边的路由函数：根据 intent 返回目标节点名"""
    return state["intent"]


def main():
    print("=== 第3章：条件路由 ===\n")

    # 构建图
    builder = StateGraph(RouterState)

    # 添加节点
    builder.add_node("router", router)
    builder.add_node("chat_handler", chat_handler)
    builder.add_node("math_handler", math_handler)
    builder.add_node("search_handler", search_handler)

    # 添加固定边
    builder.add_edge(START, "router")
    builder.add_edge("chat_handler", END)
    builder.add_edge("math_handler", END)
    builder.add_edge("search_handler", END)

    # 添加条件边：router 根据意图路由到不同处理器
    builder.add_conditional_edges(
        "router",
        route_intent,
        {
            "chat": "chat_handler",
            "math": "math_handler",
            "search": "search_handler",
        },
    )

    graph = builder.compile()

    # 测试三种不同输入
    test_inputs = [
        "你好，今天心情不错！",
        "请计算 123 + 456",
        "搜索 Python 最新版本",
    ]

    for i, user_input in enumerate(test_inputs, 1):
        print(f"--- 测试{i}：{['闲聊', '数学计算', '搜索'][i-1]} ---")
        print(f"输入: {user_input}")

        result = graph.invoke({
            "messages": [HumanMessage(content=user_input)],
            "intent": "",
        })

        print(f"回复: {result['messages'][-1].content}\n")


if __name__ == "__main__":
    main()
