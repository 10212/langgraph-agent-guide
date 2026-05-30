"""
第2章：State 管理

演示 LangGraph 的状态管理机制：
1. 裸 TypedDict（无 reducer，值被覆盖）
2. Annotated[list, add_messages]（消息追加）
3. 多节点间状态流转
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from typing import Annotated, TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from shared import get_llm


# ============================================================
# 演示1：裸 TypedDict（无 reducer）—— 值被覆盖
# ============================================================

class PlainState(TypedDict):
    """没有 reducer 的状态：节点返回的值会直接覆盖旧值"""
    items: list


def demo1_plain_typeddict():
    """演示无 reducer 时，列表字段被直接覆盖"""
    print("--- 演示1：裸 TypedDict（无 reducer，值被覆盖）---")

    # 模拟节点返回的更新
    current_state: PlainState = {"items": ["a", "b"]}
    print(f"覆盖前: {current_state}")

    # 节点返回新值，直接替换旧值
    update = {"items": ["x"]}
    current_state["items"] = update["items"]
    print(f"覆盖后: {current_state}\n")


# ============================================================
# 演示2：Annotated[list, add_messages] —— 消息追加
# ============================================================

def demo2_add_messages_reducer():
    """演示 add_messages reducer 的追加行为"""
    print("--- 演示2：Annotated[list, add_messages]（消息追加）---")

    existing = [HumanMessage(content="你好")]
    print(f"追加前消息数: {len(existing)}")

    # add_messages 会将新消息追加到已有列表
    new_messages = [AIMessage(content="你好！"), HumanMessage(content="今天天气如何？")]
    result = add_messages(existing, new_messages)
    print(f"追加后消息数: {len(result)}\n")


# ============================================================
# 演示3：多节点状态流转
# ============================================================

class WorkflowState(TypedDict):
    """自定义状态：messages 追加，current_step 覆盖"""
    messages: Annotated[list, add_messages]
    current_step: str


def node_a(state: WorkflowState) -> dict:
    """初始化节点：设置步骤，追加系统消息"""
    print("[节点 node_a] 设置 current_step = 'initialized'，追加系统消息")
    return {
        "current_step": "initialized",
        "messages": [SystemMessage(content="工作流已启动")],
    }


def node_b(state: WorkflowState) -> dict:
    """处理节点：设置步骤，追加助手消息"""
    print("[节点 node_b] 设置 current_step = 'processing'，追加助手消息")
    return {
        "current_step": "processing",
        "messages": [AIMessage(content="正在处理您的请求...")],
    }


def node_c(state: WorkflowState) -> dict:
    """总结节点：设置步骤，追加总结消息"""
    print("[节点 node_c] 设置 current_step = 'completed'，追加总结消息")
    return {
        "current_step": "completed",
        "messages": [AIMessage(content="处理完成！")],
    }


def demo3_multi_node_workflow():
    """演示多节点间的状态流转"""
    print("--- 多节点状态流转 ---\n")

    # 构建图
    builder = StateGraph(WorkflowState)
    builder.add_node("node_a", node_a)
    builder.add_node("node_b", node_b)
    builder.add_node("node_c", node_c)

    builder.add_edge(START, "node_a")
    builder.add_edge("node_a", "node_b")
    builder.add_edge("node_b", "node_c")
    builder.add_edge("node_c", END)

    graph = builder.compile()

    # 执行图
    result = graph.invoke({
        "messages": [HumanMessage(content="开始工作流")],
        "current_step": "",
    })

    # 打印最终状态
    print(f"\n最终状态:")
    print(f"  current_step: {result['current_step']}")
    print(f"  messages 数量: {len(result['messages'])}")
    print(f"  消息角色序列: {[m.type for m in result['messages']]}")


def main():
    print("=== 第2章：State 管理 ===\n")
    demo1_plain_typeddict()
    demo2_add_messages_reducer()
    demo3_multi_node_workflow()


if __name__ == "__main__":
    main()
