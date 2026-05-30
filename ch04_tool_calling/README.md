# 第4章：Tool Calling

## 核心概念

- **Tool（工具）**：LLM 可以调用的外部函数，如计算器、搜索、API 请求等。
- **Function Calling**：LLM 识别何时需要调用工具，并生成结构化的工具调用请求。
- **@tool 装饰器**：LangChain 提供的装饰器，将 Python 函数转换为 LangGraph 可识别的工具定义。
- **bind_tools()**：将工具列表绑定到 LLM，使其能够识别并生成工具调用。
- **ToolMessage**：工具执行结果的消息类型，与 AIMessage 的 tool_calls 一一对应。

## 概念讲解

Tool Calling 是让 LLM 与外部世界交互的核心机制。当用户的问题需要调用外部工具才能回答时（如数学计算、查询天气），LLM 不会直接给出答案，而是生成一个结构化的"工具调用请求"（tool_call），包含要调用的工具名和参数。我们的代码负责执行这个工具，并将结果以 ToolMessage 的形式回传给 LLM，LLM 再基于工具结果生成最终回复。

整个流程形成一个循环：**LLM 判断 → 生成 tool_calls → 执行工具 → 回传结果 → LLM 再判断**。这个循环可能多轮执行（LLM 可能需要连续调用多个工具），直到 LLM 认为不再需要调用工具为止。

本节手动实现这个闭环，不使用 `create_react_agent` 等预构建工具。核心在于 `should_continue` 条件函数：检查 AIMessage 中是否包含 `tool_calls`，有则路由到工具执行节点，无则结束。

## 图结构

```mermaid
graph LR
    START([START]) --> agent[agent: LLM 决策]
    agent -->|有 tool_calls| tools[tools: 执行工具]
    agent -->|无 tool_calls| END([END])
    tools --> agent
```

Agent 节点和 Tools 节点之间形成一个循环，直到 LLM 不再请求工具调用。

## 运行方式

```bash
cd ch04_tool_calling
python main.py
```

## 预期输出

```
=== 第4章：Tool Calling ===

--- 测试1：数学计算 ---
用户: 3 加 5 等于多少？
工具调用: add(a=3, b=5)
工具结果: 8
助手回复: 3 加 5 等于 8。

--- 测试2：天气查询 ---
用户: 北京今天天气怎么样？
工具调用: get_weather(city='北京')
工具结果: 北京：晴，气温 25°C
助手回复: 北京今天天气晴朗，气温 25 摄氏度。
```

## 关键 API

| API | 说明 |
|-----|------|
| `@tool` | 将函数装饰为 LangGraph 工具 |
| `llm.bind_tools(tools)` | 将工具绑定到 LLM，使其能生成 tool_calls |
| `AIMessage.tool_calls` | LLM 生成的工具调用列表 |
| `ToolMessage(content, tool_call_id)` | 工具执行结果消息，需与 tool_call_id 对应 |
| `add_conditional_edges()` | 添加条件边，实现循环控制 |
