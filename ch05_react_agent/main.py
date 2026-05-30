"""
Ch05 - ReAct Agent

演示两种构建 ReAct Agent 的方式：
  方式一：手动构建 agent + tools + 条件边
  方式二：create_react_agent 预构建
"""

import sys
import warnings
from pathlib import Path

from langgraph.warnings import LangGraphDeprecationWarning
warnings.filterwarnings("ignore", category=LangGraphDeprecationWarning)

# 引入 shared 模块
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from shared import get_llm

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.tools import tool
from langgraph.graph import StateGraph, MessagesState, START, END
from langgraph.prebuilt import ToolNode, create_react_agent


# ========== 定义工具 ==========

@tool
def multiply(a: int, b: int) -> int:
    """将两个数字相乘并返回结果。"""
    return a * b


@tool
def add(a: int, b: int) -> int:
    """将两个数字相加并返回结果。"""
    return a + b


@tool
def get_weather(city: str) -> str:
    """查询指定城市的天气信息。"""
    # 模拟天气数据
    weather_data = {
        "北京": "北京今天晴天，气温25°C",
        "上海": "上海今天多云，气温22°C",
        "深圳": "深圳今天小雨，气温28°C",
    }
    return weather_data.get(city, f"{city}：暂无天气数据")


# 工具列表
tools = [multiply, add, get_weather]


# ========== 方式一：手动构建 ReAct Agent ==========

def build_manual_react_agent():
    """手动构建 ReAct 循环图。"""

    # 获取绑定了工具的 LLM
    llm_with_tools = get_llm().bind_tools(tools)

    # agent 节点：调用 LLM
    def agent_node(state: MessagesState):
        system_msg = SystemMessage(content="你是一个有用的助手，可以使用工具来回答问题。请用中文回答。")
        response = llm_with_tools.invoke([system_msg] + state["messages"])
        return {"messages": [response]}

    # 条件函数：判断是否继续调用工具
    def should_continue(state: MessagesState):
        last_message = state["messages"][-1]
        if last_message.tool_calls:
            return "tools"
        return END

    # 构建图
    graph = StateGraph(MessagesState)

    # 添加节点
    graph.add_node("agent", agent_node)
    graph.add_node("tools", ToolNode(tools))

    # 添加边
    graph.add_edge(START, "agent")
    graph.add_conditional_edges("agent", should_continue, {"tools": "tools", END: END})
    graph.add_edge("tools", "agent")

    # 编译
    return graph.compile()


# ========== 方式二：create_react_agent 预构建 ==========

def build_prebuilt_react_agent():
    """使用 create_react_agent 一行创建 ReAct Agent。"""
    return create_react_agent(get_llm(), tools)


# ========== 主程序 ==========

def main():
    question = "北京天气如何？3加5等于几？"

    # ---------- 方式一 ----------
    print("=" * 50)
    print("方式一：手动构建 ReAct Agent")
    print("=" * 50)

    manual_graph = build_manual_react_agent()

    # 打印图结构
    print(f"图节点: {list(manual_graph.nodes.keys())}")

    # 运行
    print(f"\n--- 运行问题: {question} ---")
    result = manual_graph.invoke({"messages": [HumanMessage(content=question)]})

    # 打印每一步
    for msg in result["messages"]:
        if hasattr(msg, "tool_calls") and msg.tool_calls:
            for tc in msg.tool_calls:
                print(f"  Tool 调用: {tc['name']}({tc['args']})")
        elif msg.type == "tool":
            print(f"  Tool 结果: {msg.content}")
        elif msg.type == "ai" and not (hasattr(msg, "tool_calls") and msg.tool_calls):
            print(f"最终回答: {msg.content}")

    # ---------- 方式二 ----------
    print("\n" + "=" * 50)
    print("方式二：create_react_agent 预构建")
    print("=" * 50)

    prebuilt_graph = build_prebuilt_react_agent()

    print(f"\n--- 运行问题: {question} ---")
    result2 = prebuilt_graph.invoke({"messages": [HumanMessage(content=question)]})

    # 只打印最终回答
    for msg in result2["messages"]:
        if msg.type == "ai" and not (hasattr(msg, "tool_calls") and msg.tool_calls):
            print(f"最终回答: {msg.content}")

    # ---------- 对比 ----------
    print("\n" + "=" * 50)
    print("对比")
    print("=" * 50)
    print("手动构建：约 60 行核心代码，完全掌控图结构")
    print("预构建方式：1 行代码创建 Agent，适合标准场景")


if __name__ == "__main__":
    main()