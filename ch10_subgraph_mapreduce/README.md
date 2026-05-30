# 第10章：Subgraph + MapReduce

## 核心概念
- **Subgraph**：将复杂逻辑封装为子图，嵌入父图
- **Map（映射）**：将任务分发到多个处理单元
- **Reduce（归约）**：汇总所有处理结果

## 概念讲解

Subgraph（子图）是 LangGraph 中用于模块化复杂逻辑的重要机制。你可以将一个完整的 StateGraph 编译后作为节点嵌入到另一个父图中，实现逻辑封装和复用。

结合 MapReduce 模式：
1. **Map 阶段**：将输入数据拆分为多个子任务
2. **处理阶段**：子图独立处理每个子任务
3. **Reduce 阶段**：汇总所有子任务的结果

## 运行方式

```powershell
cd ch10_subgraph_mapreduce
$env:PYTHONIOENCODING="utf-8"
python main.py
```

## 预期输出

```
=== 子图 MapReduce 演示 ===

输入 3 个文档
  文档1: Python 是一种高级、解释型、通用的编程语言...
  文档2: LangGraph 是一个构建有状态、多步骤 LLM 应用的 Python 框架...
  文档3: 机器学习是人工智能的核心分支...

最终报告
[综合报告内容...]
```

## 关键 API

```python
from langgraph.graph import StateGraph, START, END

# 1. 定义并编译子图
doc_builder = StateGraph(DocState)
doc_builder.add_node("summarize", summarize_doc)
doc_builder.add_edge(START, "summarize")
doc_builder.add_edge("summarize", END)
summarize_subgraph = doc_builder.compile()

# 2. 在父图节点中调用子图
def process_with_subgraph(state: ParentState) -> dict:
    summaries = []
    for doc in state["docs"]:
        result = summarize_subgraph.invoke({"doc": doc})
        summaries.append(result["summary"])
    return {"summaries": summaries}
```

## 图结构

```
START
  |
  v
process_docs  -->  [子图 summarize_subgraph]
                      |-- doc1 --> summarize --> summary1
                      |-- doc2 --> summarize --> summary2
                      +-- doc3 --> summarize --> summary3
  |
  v
aggregate  (Reduce: 汇总所有 summary)
  |
  v
END
```
