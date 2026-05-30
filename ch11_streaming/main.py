"""
第11章：流式输出

演示 LangGraph 的三种流式输出模式：
1. stream_mode="values" — 每步返回完整状态
2. stream_mode="updates" — 只返回增量更新
3. astream_events — Token 级实时流式
"""

import asyncio
import sys
from pathlib import Path
import warnings
from langgraph.warnings import LangGraphDeprecationWarning
warnings.filterwarnings("ignore", category=LangGraphDeprecationWarning)

# 将项目根目录加入 sys.path，以便导入 shared 模块
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from langchain_core.messages import HumanMessage, AIMessage, ToolMessage
from langgraph.prebuilt import create_react_agent
from langchain_core.tools import tool
from shared import get_llm


# ── 定义工具 ──────────────────────────────────────────

@tool
def add(a: int, b: int) -> int:
    """将两个数字相加。"""
    return a + b


@tool
def multiply(a: int, b: int) -> int:
    """将两个数字相乘。"""
    return a * b


# ── 演示 1：stream_mode="values" ─────────────────────

def demo_values_stream(graph, inputs, config):
    """演示 stream_mode='values'：每个步骤返回完整状态快照。"""
    print("━━━ 演示 1：stream_mode=\"values\" ━━━")
    print("每个步骤返回完整状态快照\n")

    for i, state in enumerate(graph.stream(inputs, config, stream_mode="values"), 1):
        messages = state.get("messages", [])
        if not messages:
            continue
        latest = messages[-1]
        # 获取消息类型标签
        kind = type(latest).__name__
        # 截取内容摘要
        if isinstance(latest, AIMessage) and latest.tool_calls:
            tool_names = [tc["name"] + f"({', '.join(str(a) for a in tc['args'].values())})"
                          for tc in latest.tool_calls]
            content = f"tool_calls: [{', '.join(tool_names)}]"
        elif isinstance(latest, ToolMessage):
            content = str(latest.content)
        else:
            content = latest.content[:80]

        print(f"--- 步骤 {i} ---")
        print(f"  消息数: {len(messages)}")
        print(f"  最新消息: [{kind}] {content}")
        print()

    print()


# ── 演示 2：stream_mode="updates" ────────────────────

def demo_updates_stream(graph, inputs, config):
    """演示 stream_mode='updates'：只返回增量更新。"""
    print("━━━ 演示 2：stream_mode=\"updates\" ━━━")
    print("只返回增量更新\n")

    for i, update in enumerate(graph.stream(inputs, config, stream_mode="updates"), 1):
        # update 是 {节点名: 更新内容} 的字典
        for node_name, node_output in update.items():
            messages = node_output.get("messages", [])
            if not messages:
                continue
            latest = messages[-1]

            if isinstance(latest, AIMessage) and latest.tool_calls:
                tool_names = [tc["name"] + f"({', '.join(str(a) for a in tc['args'].values())})"
                              for tc in latest.tool_calls]
                content = f"tool_calls: [{', '.join(tool_names)}]"
            elif isinstance(latest, ToolMessage):
                content = str(latest.content)
            else:
                content = latest.content[:80]

            kind = type(latest).__name__
            print(f"--- 更新 {i} ---")
            print(f"  节点: {node_name}")
            print(f"  内容: {kind} {content}")
            print()

    print()


# ── 演示 3：astream_events Token 级流式 ──────────────

async def demo_token_stream(graph, inputs, config):
    """演示 Token 级流式输出：实时逐 token 打印。"""
    print("━━━ 演示 3：astream_events Token 级流式 ━━━")
    print("实时逐 token 输出：\n")

    async for event in graph.astream_events(inputs, config, version="v2"):
        kind = event["event"]
        if kind == "on_chat_model_stream":
            chunk = event["data"]["chunk"]
            # chunk 可能是 AIMessageChunk，content 可能是字符串或列表
            content = chunk.content
            if isinstance(content, str) and content:
                print(content, end="", flush=True)
    print("\n")


# ── 主程序 ────────────────────────────────────────────

def main():
    print("=== 第11章：流式输出 ===\n")

    # 构建带工具的 ReAct Agent
    tools = [add, multiply]
    llm = get_llm()
    graph = create_react_agent(llm, tools)

    # 测试输入
    inputs = {"messages": [HumanMessage(content="计算 3 + 5，然后乘以 2")]}
    # 每个演示使用独立的 config（避免 checkpoint 冲突）
    config_values = {"configurable": {"thread_id": "stream-values"}}
    config_updates = {"configurable": {"thread_id": "stream-updates"}}
    config_token = {"configurable": {"thread_id": "stream-token"}}

    # 演示 1：values 模式
    demo_values_stream(graph, inputs, config_values)

    # 演示 2：updates 模式
    demo_updates_stream(graph, inputs, config_updates)

    # 演示 3：Token 级流式（异步）
    asyncio.run(demo_token_stream(graph, inputs, config_token))


if __name__ == "__main__":
    main()
