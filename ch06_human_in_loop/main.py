"""
Ch06 - Human-in-the-Loop

演示断点机制：
  1. 编译图时设置 interrupt_before=["tools"]
  2. 第一次 invoke → 暂停在 tools 节点前
  3. get_state → 查看 pending tool_calls
  4. 模拟人工审核（代码中自动批准）
  5. 第二次 invoke(None, config) → 继续执行
"""

import sys
from pathlib import Path

# 引入 shared 模块
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from shared import get_llm

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.tools import tool
from langgraph.graph import StateGraph, MessagesState, START, END
from langgraph.prebuilt import ToolNode
from langgraph.checkpoint.memory import MemorySaver


# ========== 定义工具 ==========

@tool
def get_weather(city: str) -> str:
    """查询指定城市的天气信息。"""
    weather_data = {
        "北京": "北京今天晴天，气温25°C",
        "上海": "上海今天多云，气温22°C",
        "深圳": "深圳今天小雨，气温28°C",
    }
    return weather_data.get(city, f"{city}：暂无天气数据")


@tool
def send_email(to: str, subject: str, body: str) -> str:
    """发送邮件（模拟）。"""
    return f"邮件已发送至 {to}，主题：{subject}"


tools = [get_weather, send_email]


# ========== 构建带断点的 ReAct 图 ==========

def build_human_in_loop_graph():
    """构建在工具调用前暂停的 ReAct 图。"""

    llm_with_tools = get_llm().bind_tools(tools)

    def agent_node(state: MessagesState):
        system_msg = SystemMessage(content="你是一个有用的助手，可以使用工具来回答问题。请用中文回答。")
        response = llm_with_tools.invoke([system_msg] + state["messages"])
        return {"messages": [response]}

    def should_continue(state: MessagesState):
        last_message = state["messages"][-1]
        if last_message.tool_calls:
            return "tools"
        return END

    # 构建图
    graph = StateGraph(MessagesState)
    graph.add_node("agent", agent_node)
    graph.add_node("tools", ToolNode(tools))
    graph.add_edge(START, "agent")
    graph.add_conditional_edges("agent", should_continue, {"tools": "tools", END: END})
    graph.add_edge("tools", "agent")

    # 关键：编译时设置断点，在 tools 节点执行前暂停
    memory = MemorySaver()
    return graph.compile(checkpointer=memory, interrupt_before=["tools"])


# ========== 主程序 ==========

def main():
    print("=" * 50)
    print("Human-in-the-Loop 演示")
    print("=" * 50)

    graph = build_human_in_loop_graph()

    # 配置：指定 thread_id 用于状态持久化
    config = {"configurable": {"thread_id": "hitl-demo"}}

    # 第一次 invoke：发送问题
    question = "北京天气如何？"
    print(f"\n--- 第一次 invoke：发送问题 ---")
    print(f"问题: {question}")

    graph.invoke({"messages": [HumanMessage(content=question)]}, config)

    # 图已暂停在 tools 节点前
    print("\n--- 图已暂停！等待人工审核 ---")
    print("暂停原因: interrupt_before=['tools']")

    # 查看当前状态
    snapshot = graph.get_state(config)

    # 打印即将进入的节点
    if snapshot.next:
        print(f"当前节点: 即将进入 {', '.join(snapshot.next)} 节点")

    # 查看 pending tool_calls
    last_msg = snapshot.values["messages"][-1]
    if hasattr(last_msg, "tool_calls") and last_msg.tool_calls:
        print("\nPending tool_calls:")
        for tc in last_msg.tool_calls:
            print(f"  工具: {tc['name']}")
            print(f"  参数: {tc['args']}")
            print(f"  ID: {tc['id']}")

    # 模拟人工审核：批准执行
    print("\n--- 模拟人工审核：批准执行 ---")

    # 第二次 invoke：传 None 继续执行
    print("\n--- 第二次 invoke(None, config)：继续执行 ---")
    result = graph.invoke(None, config)

    # 打印最终结果
    for msg in result["messages"]:
        if msg.type == "ai" and not (hasattr(msg, "tool_calls") and msg.tool_calls):
            print(f"\n最终回答: {msg.content}")

    # 流程总结
    print("\n" + "=" * 50)
    print("流程总结")
    print("=" * 50)
    print("1. invoke 发送问题 → 图在 tools 节点前暂停")
    print("2. get_state 查看 pending tool_calls → 人工审核")
    print("3. invoke(None, config) → 继续执行，获得最终结果")


if __name__ == "__main__":
    main()