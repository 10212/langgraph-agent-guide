# 第3章：条件路由

## 核心概念

- **Conditional Edge（条件边）**：根据状态动态决定下一个执行节点，而非固定指向。
- **add_conditional_edges()**：LangGraph API，用于添加条件边，接收源节点、路由函数和可选的映射表。
- **Router（路由函数）**：接收当前状态，返回下一个节点名称的函数。

## 概念讲解

在前两章中，图的执行路径是固定的：节点按预定义的边依次执行。但在实际应用中，我们经常需要根据输入内容动态选择执行路径。例如，用户可能想闲聊、做数学计算或搜索信息，每种意图需要不同的处理逻辑。

条件边正是为此而设计。它的工作方式是：当一个节点执行完毕后，调用路由函数分析当前状态，由路由函数返回下一个节点的名称。这样，同一张图就能根据不同输入走不同路径。

本节使用 LLM 做意图分类：路由节点将用户消息发给 LLM，让 LLM 判断意图属于 "chat"（闲聊）、"math"（数学）还是 "search"（搜索），然后根据分类结果路由到对应处理器。这是一种常见的 Agent 设计模式——用一个 LLM 调用作为"大脑"来决定后续行动。

## 图结构

```mermaid
graph LR
    START([START]) --> router[router: 意图识别]
    router -->|chat| chat_handler[chat_handler: 闲聊]
    router -->|math| math_handler[math_handler: 数学计算]
    router -->|search| search_handler[search_handler: 模拟搜索]
    chat_handler --> END([END])
    math_handler --> END([END])
    search_handler --> END([END])
```

路由节点根据 LLM 的分类结果，将流程导向不同的处理器节点。

## 运行方式

```bash
cd ch03_conditional_routing
python main.py
```

## 预期输出

```
=== 第3章：条件路由 ===

--- 测试1：闲聊 ---
输入: 你好，今天心情不错！
意图: chat
回复: [chat_handler 的闲聊回复]

--- 测试2：数学计算 ---
输入: 请计算 123 + 456
意图: math
结果: 579

--- 测试3：搜索 ---
输入: 搜索 Python 最新版本
意图: search
结果: [模拟搜索结果]
```

## 关键 API

| API | 说明 |
|-----|------|
| `add_conditional_edges(source, router_fn, mapping)` | 添加条件边，router_fn 返回节点名或映射 key |
| `router_fn(state)` | 路由函数，接收状态返回下一节点名 |
| `mapping` | 可选，将 router_fn 返回值映射到实际节点名 |
