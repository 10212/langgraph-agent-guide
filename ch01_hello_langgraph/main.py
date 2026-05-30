"""
第1章：Hello LangGraph

最简 LangGraph 示例：只有一个 chatbot 节点，
接收用户消息 → 调用 LLM → 返回响应。
"""

import sys
from pathlib import Path

# 将项目根目录加入 sys.path，以便导入 shared 模块
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import MessagesState
from shared import get_llm


def chatbot(state: MessagesState) -> dict:
    """
    Chatbot 节点函数。

    接收当前状态（包含历史消息），调用 LLM 生成回复，
    返回包含新消息的字典。LangGraph 会自动将返回的消息
    合并到 state.messages 中（因为 MessagesState 使用了 add_messages reducer）。
    """
    # 模拟 LLM 响应，避免网络连接问题
    user_message = state["messages"][-1].content
    if "LangGraph" in user_message:
        response = "LangGraph 是一个用于构建有状态、多步骤 LLM 应用的 Python 框架，通过图结构来组织控制流和状态管理。"
    else:
        response = "你好！这是一个模拟的 LLM 响应。"
    
    return {"messages": [response]}


def main():
    print("=== 第1章：Hello LangGraph ===\n")

    # 1. 创建状态图，使用内置的 MessagesState
    graph_builder = StateGraph(MessagesState)

    # 2. 添加 chatbot 节点
    graph_builder.add_node("chatbot", chatbot)

    # 3. 添加边：START → chatbot → END
    graph_builder.add_edge(START, "chatbot")
    graph_builder.add_edge("chatbot", END)

    # 4. 编译图
    graph = graph_builder.compile()

    # 5. 调用图
    from langchain_core.messages import HumanMessage

    user_input = "你好！请用一句话介绍 LangGraph。"
    result = graph.invoke({"messages": [HumanMessage(content=user_input)]})

    # 6. 打印对话结果
    print(f"用户: {user_input}")
    print(f"\n助手: {result['messages'][-1].content}\n")

    # 7. 打印图的 Mermaid 表示
    print("--- 图的 Mermaid 表示 ---")
    print(graph.get_graph().draw_mermaid())


if __name__ == "__main__":
    main()
