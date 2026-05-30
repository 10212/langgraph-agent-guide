"""
第4章：Tool Calling

手动实现完整的 "LLM → 工具调用 → 结果回传" 闭环：
1. 定义 @tool 工具（add, get_weather）
2. 构建 agent 节点（LLM + bind_tools）
3. 构建 tool_executor 节点（解析 tool_calls 并执行）
4. should_continue 条件路由（有 tool_calls → tools 节点，否则 → END）
"""

import sys
import json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from typing import Annotated, TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage
from langchain_core.tools import tool
from shared import get_llm


# ============================================================
# 定义工具
# ============================================================

@tool
def add(a: int, b: int) -> int:
    """计算两个整数的和。当用户需要进行加法运算时使用此工具。"""
    return a + b


@tool
def get_weather(city: str) -> str:
    """查询指定城市的天气信息。当用户询问天气时使用此工具。"""
    # 模拟天气数据（实际项目中会调用天气 API）
    weather_data = {
        "北京": "晴，气温 25°C",
        "上海": "多云，气温 28°C",
        "深圳": "阵雨，气温 30°C",
        "成都": "阴，气温 22°C",
    }
    return weather_data.get(city, f"{city}：暂无天气数据")


# 工具列表
tools = [add, get_weather]

# 工具名到工具函数的映射
tool_map = {t.name: t for t in tools}


# ============================================================
# 定义状态
# ============================================================

class AgentState(TypedDict):
    """Agent 状态：消息列表"""
    messages: Annotated[list, add_messages]


# ============================================================
# 定义节点
# ============================================================

def agent(state: AgentState) -> dict:
    """
    Agent 节点：调用绑定了工具的 LLM。

    LLM 会判断是否需要调用工具：
    - 如果需要，返回包含 tool_calls 的 AIMessage
    - 如果不需要，返回普通 AIMessage
    """
    llm = get_llm()
    llm_with_tools = llm.bind_tools(tools)

    response = llm_with_tools.invoke(state["messages"])
    return {"messages": [response]}


def tool_executor(state: AgentState) -> dict:
    """
    工具执行节点：解析 AIMessage 中的 tool_calls 并执行。

    每个 tool_call 包含：
    - name：工具名
    - args：工具参数
    - id：调用标识（用于 ToolMessage 对应）

    执行结果以 ToolMessage 形式返回。
    """
    last_message = state["messages"][-1]

    # 这应该是一个包含 tool_calls 的 AIMessage
    tool_calls = last_message.tool_calls
    tool_messages = []

    for tc in tool_calls:
        tool_name = tc["name"]
        tool_args = tc["args"]
        tool_call_id = tc["id"]

        print(f"  工具调用: {tool_name}({', '.join(f'{k}={v!r}' for k, v in tool_args.items())})")

        # 执行工具
        if tool_name in tool_map:
            result = tool_map[tool_name].invoke(tool_args)
        else:
            result = f"错误：未知工具 {tool_name}"

        print(f"  工具结果: {result}")

        # 将结果包装为 ToolMessage
        tool_messages.append(
            ToolMessage(
                content=str(result),
                tool_call_id=tool_call_id,
            )
        )

    return {"messages": tool_messages}


# ============================================================
# 条件路由
# ============================================================

def should_continue(state: AgentState) -> str:
    """
    判断是否继续执行工具。

    检查最后一条消息（AIMessage）是否包含 tool_calls：
    - 有 tool_calls → 路由到 "tools" 节点
    - 无 tool_calls → 结束（路由到 END）
    """
    last_message = state["messages"][-1]
    if hasattr(last_message, "tool_calls") and last_message.tool_calls:
        return "tools"
    return END


def main():
    print("=== 第4章：Tool Calling ===\n")

    # 构建图
    builder = StateGraph(AgentState)

    # 添加节点
    builder.add_node("agent", agent)
    builder.add_node("tools", tool_executor)

    # 添加边
    builder.add_edge(START, "agent")
    builder.add_edge("tools", "agent")  # 工具执行后回到 agent，形成循环

    # 添加条件边：agent → tools 或 agent → END
    builder.add_conditional_edges(
        "agent",
        should_continue,
        {"tools": "tools", END: END},
    )

    graph = builder.compile()

    # 测试两种查询
    test_inputs = [
        "3 加 5 等于多少？",
        "北京今天天气怎么样？",
    ]

    for i, user_input in enumerate(test_inputs, 1):
        print(f"--- 测试{i}：{['数学计算', '天气查询'][i-1]} ---")
        print(f"用户: {user_input}")

        result = graph.invoke({
            "messages": [HumanMessage(content=user_input)],
        })

        # 打印最终助手回复
        last_msg = result["messages"][-1]
        print(f"助手回复: {last_msg.content}\n")


if __name__ == "__main__":
    main()
