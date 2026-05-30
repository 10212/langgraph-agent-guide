# 第1章：Hello LangGraph

## 核心概念

- **Graph（图）**：LangGraph 的核心抽象，由节点和边组成的有向图，描述了应用的执行流程。
- **Node（节点）**：图中的处理单元，每个节点是一个 Python 函数，接收当前状态、返回状态更新。
- **Edge（边）**：节点之间的连接，定义执行顺序。包括普通边和条件边。
- **StateGraph（状态图）**：LangGraph 提供的图构建器，以状态对象为核心驱动节点间数据流转。

## 概念讲解

LangGraph 的核心思想是**用图来组织 LLM 应用的控制流**。每个节点是一个处理步骤（如调用 LLM、执行工具），边定义步骤之间的执行顺序，而状态则在节点之间自动传递和更新。

最简单的 LangGraph 应用只有一个节点：接收用户消息 → 调用 LLM → 返回响应。即便如此，它已经展示了 LangGraph 的基本范式：定义状态类型 → 添加节点 → 添加边 → 编译 → 调用。

`MessagesState` 是 LangGraph 内置的状态类型，专门用于对话场景。它包含一个 `messages` 字段，类型为 `Annotated[list, add_messages]`，这意味着新消息会**追加**到已有消息列表，而非覆盖。这正好符合对话的语义：历史消息不断积累，LLM 基于完整上下文生成回复。

## 图结构

```mermaid
graph LR
    START([START]) --> chatbot[chatbot 节点]
    chatbot --> END([END])
```

整个图非常简单：起始 → chatbot 节点 → 结束。chatbot 节点负责调用 LLM 并返回新消息。

## 运行方式

```bash
# 确保已安装依赖并在项目根目录下
cd ch01_hello_langgraph
python main.py
```

## 预期输出

```
=== 第1章：Hello LangGraph ===

用户: 你好！请用一句话介绍 LangGraph。

助手: 
LangGraph 是一个用于构建状态化大型语言模型应用的图结构框架，支持复杂工作流和智能体开发。

--- 图的 Mermaid 表示 ---
---
config:
  flowchart:
    curve: linear
---
graph TD;
        __start__([<p>__start__</p>]):::first
        chatbot(chatbot)
        __end__([<p>__end__</p>]):::last
        __start__ --> chatbot;
        chatbot --> __end__;
        classDef default fill:#f2f0ff,line-height:1.2
        classDef first fill-opacity:0
        classDef last fill:#bfb6fc

```

## 关键 API

| API | 说明 |
|-----|------|
| `StateGraph(MessagesState)` | 创建以 MessagesState 为状态类型的图构建器 |
| `add_node(name, fn)` | 添加节点，name 为节点名，fn 为处理函数 |
| `add_edge(START, name)` | 添加从起始点到节点的边 |
| `add_edge(name, END)` | 添加从节点到终点的边 |
| `compile()` | 编译图，返回可执行的 CompiledGraph |
| `invoke({"messages": [...]})` | 执行图，传入初始状态 |
| `graph.get_graph().draw_mermaid()` | 获取图的 Mermaid 表示 |
