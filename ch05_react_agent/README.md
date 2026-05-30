# Ch05 - ReAct Agent

## 核心概念

**ReAct 循环**（Reasoning + Acting）是 Agent 最经典的执行模式：LLM 先推理该做什么，然后调用工具执行动作，再根据结果继续推理，直到得出最终答案。这个"思考→行动→观察"的循环构成了 Agent 的核心运行机制。

在 LangGraph 中，ReAct 循环通过**条件边**（conditional edge）实现：`should_continue` 函数检查 LLM 的输出中是否包含 `tool_calls`。如果有，路由到工具执行节点；如果没有，说明 LLM 已经给出最终回答，路由到 `END` 结束。这种方式将 Agent 的自主决策能力显式地表达为图结构。

LangGraph 提供了两种构建 ReAct Agent 的方式：**手动构建**让你完全掌控图的结构和每个节点的逻辑，适合需要自定义行为的场景；**预构建方式** `create_react_agent` 一行代码即可创建完整的 ReAct 图，适合快速原型和标准场景。

## 运行方式

```bash
python main.py
```

确保项目根目录有 `.env` 文件并配置了 `OPENAI_API_KEY`。

## 预期输出

```
========== 方式一：手动构建 ReAct Agent ==========
图节点: ['agent', 'tools']
图边: [StartNode -> agent, agent -> tools, agent -> EndNode, tools -> agent]

--- 运行问题: 北京天气如何？3加5等于几？ ---
Agent 推理中...
Tool 调用: get_weather(city='北京')
Tool 结果: 北京今天晴天，气温25°C
Agent 推理中...
Tool 调用: add(a=3, b=5)
Tool 结果: 8
Agent 推理中...
最终回答: 北京今天晴天，气温25°C；3加5等于8。

========== 方式二：create_react_agent 预构建 ==========
--- 运行问题: 北京天气如何？3加5等于几？ ---
最终回答: 北京今天晴天，气温25°C；3加5等于8。

========== 对比 ==========
手动构建：约 60 行核心代码，完全掌控图结构
预构建方式：1 行代码创建 Agent，适合标准场景
```

## 关键 API

| API | 说明 |
|-----|------|
| `StateGraph(MessagesState)` | 使用消息列表作为状态的图 |
| `graph.add_node("agent", call_model)` | 添加 agent 节点 |
| `graph.add_node("tools", ToolNode(tools))` | 添加工具执行节点 |
| `graph.add_conditional_edges("agent", should_continue)` | 添加条件边 |
| `should_continue(state)` | 判断是否有 tool_calls |
| `ToolNode(tools)` | 自动执行 tool_calls 并返回 ToolMessage |
| `create_react_agent(get_llm(), tools)` | 一行创建 ReAct Agent |
| `llm.bind_tools(tools)` | 将工具绑定到 LLM |

## 架构图

```mermaid
graph TD
    START([开始]) --> agent[Agent 节点<br/>LLM + bind_tools]
    agent -->|有 tool_calls| tools[Tools 节点<br/>执行工具调用]
    agent -->|无 tool_calls| END([结束])
    tools --> agent

    style agent fill:#4A90D9,color:#fff
    style tools fill:#7B68EE,color:#fff
    style START fill:#52C41A,color:#fff
    style END fill:#FF4D4F,color:#fff
```