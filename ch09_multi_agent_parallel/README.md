# 第9章：Multi-Agent 并行模式

## 核心概念
- **Send() API**：动态分发任务到并行节点
- **Fan-out/Fan-in**：分散处理 -> 汇总结果
- **并行执行**：多个 Worker 同时处理子任务

## 概念讲解

在复杂的 Agent 应用中，经常需要同时处理多个子任务。LangGraph 的 Send() API 允许你将列表中的每个项目动态分发到不同的节点，实现并行处理。这种模式称为 Fan-out（分散）和 Fan-in（汇总）。

Send() 的关键特性：
1. **动态路由**：根据运行时状态决定目标节点
2. **并行执行**：多个节点同时运行
3. **状态聚合**：自动收集所有并行结果

## 运行方式

```powershell
cd ch09_multi_agent_parallel
$env:PYTHONIOENCODING="utf-8"
python main.py
```

## 预期输出

```
开始并行处理 3 个主题...
  [并行] 主题「人工智能」摘要已生成
  [并行] 主题「机器学习」摘要已生成
  [并行] 主题「深度学习」摘要已生成
  [汇总] 报告已生成

并行处理完成！
最终报告
[综合报告内容...]
```

## 关键 API

```python
from langgraph.types import Send

def fanout(state: OverallState) -> List[Send]:
    return [Send("summarize_topic", {"topic": t}) for t in state["topics"]]

builder.add_conditional_edges(START, fanout, ["summarize_topic"])
builder.add_edge("summarize_topic", "aggregate")
builder.add_edge("aggregate", END)
```

## 图结构

```
START
  |
  v (conditional_edges / Send)
  |-- summarize_topic(topic="人工智能")
  |-- summarize_topic(topic="机器学习")
  +-- summarize_topic(topic="深度学习")
  |
  v
aggregate
  |
  v
END
```
