# 第2章：State 管理

## 核心概念

- **State（状态）**：LangGraph 图中节点间共享的数据对象，驱动整个图的执行。
- **TypedDict**：Python 类型提示工具，用于定义状态的结构（有哪些字段、什么类型）。
- **Annotated**：typing 模块提供的注解语法，LangGraph 利用它为字段附加 reducer 函数。
- **Reducer**：定义状态字段在节点返回后如何更新的函数。无 reducer 则直接覆盖，有 reducer 则按规则合并。

## 概念讲解

LangGraph 的状态管理是其最核心的设计。每个节点函数接收当前状态，返回一个字典表示状态更新。LangGraph 根据字段是否声明了 reducer 来决定如何应用更新：**没有 reducer 的字段直接用新值覆盖旧值，有 reducer 的字段则调用 reducer 函数合并新旧值。**

这种设计在对话场景中尤为重要。消息列表需要不断追加（每轮对话都会产生新消息），如果直接覆盖，历史消息就会丢失。LangGraph 内置的 `add_messages` reducer 正是为此而生：它将新消息追加到已有列表，而不是替换。

`MessagesState` 是 LangGraph 预定义的状态类型，等价于 `TypedDict("MessagesState", {"messages": Annotated[list, add_messages]})`。在实际项目中，我们往往需要自定义状态，既保留消息追加行为，又添加自己的业务字段（如当前步骤、计数器等）。

## 图结构

```mermaid
graph LR
    START([START]) --> node_a[node_a: 初始化]
    node_a --> node_b[node_b: 处理消息]
    node_b --> node_c[node_c: 总结]
    node_c --> END([END])
```

三个节点依次执行，每个节点修改状态的不同字段。注意 `messages` 字段会被追加而非覆盖，而 `current_step` 字段则被直接替换。

## 运行方式

```bash
cd ch02_state_management
python main.py
```

## 预期输出

```
=== 第2章：State 管理 ===

--- 演示1：裸 TypedDict（无 reducer，值被覆盖）---
覆盖前: {'items': ['a', 'b']}
覆盖后: {'items': ['x']}

--- 演示2：Annotated[list, add_messages]（消息追加）---
追加前消息数: 1
追加后消息数: 3

--- 多节点状态流转 ---

[节点 node_a] 设置 current_step = 'initialized'，追加系统消息
[节点 node_b] 设置 current_step = 'processing'，追加助手消息
[节点 node_c] 设置 current_step = 'completed'，追加总结消息

最终状态:
  current_step: completed
  messages 数量: 4
  消息角色序列: ['human', 'system', 'ai', 'ai']
```

## 关键 API

| API | 说明 |
|-----|------|
| `TypedDict` | 定义状态结构，声明字段名和类型 |
| `Annotated[type, reducer]` | 为字段附加 reducer 函数 |
| `add_messages` | 内置 reducer，将新消息追加到列表 |
| `MessagesState` | 内置状态类型，等价于含 `Annotated[list, add_messages]` 的 TypedDict |
