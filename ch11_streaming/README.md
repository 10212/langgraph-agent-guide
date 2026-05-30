# 第11章：流式输出

## 核心概念

- **stream() / astream()**：LangGraph 提供的流式执行接口，让图在运行过程中逐步产出中间结果，而非等待全部完成后再返回。
- **stream_mode**：控制流式输出的粒度和格式。"values" 返回每步完整状态，"updates" 只返回增量更新，"messages" 专门用于消息场景的 token 级流式。
- **astream_events**：异步事件流接口，提供最细粒度的回调事件（包括 LLM token 生成、工具调用等），适合构建实时交互界面。

## 概念讲解

在实际应用中，用户等待 Agent 完成全部推理可能需要十几秒甚至更久。流式输出解决了这个体验问题——它让应用在 Agent 执行的每个阶段都能向前端推送进展，无论是中间步骤的展示还是逐字打印回复，用户都能感知到"系统在干活"。

LangGraph 提供了三种主要的流式模式。stream_mode="values" 在每个节点执行后返回完整的状态快照，适合需要了解全局状态变化的场景（如调试）；stream_mode="updates" 只返回节点产生的增量更新，更轻量，适合关注"这一步做了什么"的场景；stream_events 则是最底层的事件流，能捕获到 LLM 逐 token 生成的过程，是构建打字机效果的关键。

对于 ReAct Agent 而言，流式输出还有一个额外价值：Agent 的中间推理步骤（工具调用、观察结果）可以实时展示，让用户理解 Agent "为什么这么做"，而不只是看到一个最终答案。

## 流式模式对比

`mermaid
flowchart TB
    subgraph values["stream_mode = values"]
        direction TB
        v1["完整 state (步骤1)"]
        v2["完整 state (步骤2)"]
        v3["完整 state (步骤3)"]
        v1 --> v2 --> v3
    end

    subgraph updates["stream_mode = updates"]
        direction TB
        u1["增量更新 (步骤1)"]
        u2["增量更新 (步骤2)"]
        u3["增量更新 (步骤3)"]
        u1 --> u2 --> u3
    end

    subgraph events["astream_events"]
        direction TB
        e1["on_chat_model_start"]
        e2["on_chat_model_stream (token)"]
        e3["on_chat_model_end"]
        e4["on_tool_start"]
        e5["on_tool_end"]
        e1 --> e2 --> e3 --> e4 --> e5
    end
`

## 运行方式

`ash
cd ch11_streaming
python main.py
`

## 预期输出

`
=== 第11章：流式输出 ===

━━━ 演示 1：stream_mode="values" ━━━
每个步骤返回完整状态快照

--- 步骤 1 ---
  消息数: 2
  最新消息: [HumanMessage] 计算 3 + 5，然后乘以 2

--- 步骤 2 ---
  消息数: 3
  最新消息: [AIMessage] tool_calls: [add(3, 5)]

--- 步骤 3 ---
  消息数: 4
  最新消息: [ToolMessage] 8

--- 步骤 4 ---
  消息数: 5
  最新消息: [AIMessage] tool_calls: [multiply(8, 2)]

--- 步骤 5 ---
  消息数: 6
  最新消息: [ToolMessage] 16

--- 步骤 6 ---
  消息数: 7
  最新消息: [AIMessage] 3 + 5 = 8，8 × 2 = 16

━━━ 演示 2：stream_mode="updates" ━━━
只返回增量更新

--- 更新 1 ---
  节点: agent
  内容: AIMessage tool_calls: [add(3, 5)]

--- 更新 2 ---
  节点: tools
  内容: ToolMessage 8

--- 更新 3 ---
  节点: agent
  内容: AIMessage tool_calls: [multiply(8, 2)]

--- 更新 4 ---
  节点: tools
  内容: ToolMessage 16

--- 更新 5 ---
  节点: agent
  内容: AIMessage 3 + 5 = 8，8 × 2 = 16

━━━ 演示 3：astream_events Token 级流式 ━━━
实时逐 token 输出：

3 + 5 等于 8，8 乘以 2 等于 16。所以最终结果是 16。
`

## 关键 API

| API | 说明 |
|-----|------|
| graph.stream(inputs, config, stream_mode="values") | 流式执行，每个节点执行后返回完整状态 |
| graph.stream(inputs, config, stream_mode="updates") | 流式执行，只返回节点产生的增量更新 |
| graph.astream_events(inputs, config, version="v2") | 异步事件流，捕获 token 级别的生成过程 |
| event["event"] | 事件类型，如 on_chat_model_stream、on_tool_end |
| event["data"]["chunk"] | token 级流式事件中的内容片段 |
