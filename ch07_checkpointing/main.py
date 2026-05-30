"""
Ch07 - 持久化与检查点

演示 Checkpoint 机制：
  1. 使用 MemorySaver 作为 checkpointer
  2. 同一 thread_id 多次 invoke 保持上下文连续
  3. 不同 thread_id 隔离对话
  4. 查看 checkpoint 历史快照
"""

import sys
from pathlib import Path

# 引入 shared 模块
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from shared import get_llm

from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import StateGraph, MessagesState, START, END
from langgraph.checkpoint.memory import MemorySaver


# ========== 构建带检查点的 Chatbot ==========

def build_chatbot_with_checkpoint():
    """构建一个简单的 chatbot，启用 MemorySaver 检查点。"""

    llm = get_llm()

    def chatbot(state: MessagesState):
        system_msg = SystemMessage(content="你是一个友好的对话助手。请用中文简洁回答。")
        response = llm.invoke([system_msg] + state["messages"])
        return {"messages": [response]}

    # 构建图
    graph = StateGraph(MessagesState)
    graph.add_node("chatbot", chatbot)
    graph.add_edge(START, "chatbot")
    graph.add_edge("chatbot", END)

    # 编译时启用 MemorySaver 检查点
    memory = MemorySaver()
    return graph.compile(checkpointer=memory)


# ========== 主程序 ==========

def main():
    graph = build_chatbot_with_checkpoint()

    # ---------- 同一 thread_id 的连续对话 ----------
    config_1 = {"configurable": {"thread_id": "thread-1"}}
    config_2 = {"configurable": {"thread_id": "thread-2"}}

    print("=" * 50)
    print("对话 1：thread-1")
    print("=" * 50)

    # 第一次 invoke：介绍自己
    print("\n用户: 我叫小明")
    result1 = graph.invoke(
        {"messages": [HumanMessage(content="我叫小明")]},
        config_1,
    )
    ai_msg_1 = result1["messages"][-1].content
    print(f"助手: {ai_msg_1}")

    # 第二次 invoke：同一 thread_id，应该记得名字
    print("\n用户: 我叫什么名字？")
    result2 = graph.invoke(
        {"messages": [HumanMessage(content="我叫什么名字？")]},
        config_1,
    )
    ai_msg_2 = result2["messages"][-1].content
    print(f"助手: {ai_msg_2}")

    # ---------- 不同 thread_id 的隔离对话 ----------
    print("\n" + "=" * 50)
    print("对话 2：thread-2")
    print("=" * 50)

    # 第三次 invoke：不同 thread_id，不应该知道名字
    print("\n用户: 我叫什么名字？")
    result3 = graph.invoke(
        {"messages": [HumanMessage(content="我叫什么名字？")]},
        config_2,
    )
    ai_msg_3 = result3["messages"][-1].content
    print(f"助手: {ai_msg_3}")

    # ---------- 查看 checkpoint 历史 ----------
    print("\n" + "=" * 50)
    print("Checkpoint 历史记录 (thread-1)")
    print("=" * 50)

    checkpoints = list(graph.get_state_history(config_1))
    for i, cp in enumerate(checkpoints):
        msg_count = len(cp.values.get("messages", []))
        print(f"\nCheckpoint {i + 1}:")
        print(f"  Step: {cp.metadata.get('step', 'N/A')}")
        print(f"  消息数: {msg_count}")
        # 打印每条消息的概要
        for msg in cp.values.get("messages", []):
            role = "用户" if msg.type == "human" else "助手"
            content_preview = msg.content[:50] + "..." if len(msg.content) > 50 else msg.content
            print(f"    [{role}] {content_preview}")

    print(f"\n共 {len(checkpoints)} 个 checkpoint")


if __name__ == "__main__":
    main()