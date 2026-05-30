# 第12章：RAG Agent

## 核心概念

- **RAG（Retrieval-Augmented Generation）**：检索增强生成，先从知识库检索相关文档，再让 LLM 基于检索结果生成回答，有效减少幻觉。
- **文档切分**：将长文档拆分为固定长度的片段，以便进行向量化和检索。切分粒度影响检索精度——太粗会引入噪声，太细则丢失上下文。
- **向量检索**：将文本通过 Embedding 模型转化为向量，用余弦相似度在向量空间中找到最相关的文档片段。FAISS 是常用的高效向量索引库。

## 概念讲解

传统 LLM 只能基于训练数据回答问题，对私有知识或最新信息无能为力。RAG 通过"先检索、再生成"的范式解决了这个问题：先把文档切分成片段并建立向量索引，当用户提问时，检索最相关的片段，然后把这些片段作为上下文交给 LLM 生成回答。

在 Agent 架构中，RAG 可以封装为一个 @tool，让 Agent 自主决定何时需要检索。这比"每次都检索"更灵活——简单常识问题 Agent 可以直接回答，涉及专业知识时才调用检索工具。这种设计也便于扩展：未来添加更多工具（如网络搜索、数据库查询），Agent 可以自主编排多个信息源。

本章实现了 FAISS 向量检索和关键词匹配两种策略，并自动降级：如果系统安装了 aiss-cpu，就使用语义向量检索；否则退回到简单的关键词匹配，确保代码在所有环境下都能运行。

## 架构图

`mermaid
flowchart TB
    START([START]) --> agent[ReAct Agent]
    agent -->|需要检索| retrieve["retrieve 工具\n（向量/关键词检索）"]
    agent -->|直接回答| END([END])
    retrieve -->|返回文档片段| agent
    agent -->|基于检索结果回答| END
`

## 运行方式

`ash
cd ch12_rag_agent
python main.py
`

## 预期输出

`
=== 第12章：RAG Agent ===

加载文档: 1 个文件
文档片段数: 5
检索方式: FAISS 向量检索

━━━ 问题 1：需要检索 ━━━
问题: LangGraph 的核心概念有哪些？

Agent 回答:
LangGraph 的核心概念包括：
1. StateGraph（状态图）—— 用图结构组织状态流转
2. Node（节点）—— 图中的处理单元，对应 Python 函数
3. Edge（边）—— 定义节点间的执行顺序，包括条件边

来源: [langgraph_intro.txt 片段 1]

━━━ 问题 2：直接回答 ━━━
问题: 1 + 1 等于几？

Agent 回答:
1 + 1 等于 2。
`

## 关键 API

| API | 说明 |
|-----|------|
| FAISS.from_texts(texts, embedding) | 用文本列表和 Embedding 模型构建 FAISS 向量索引 |
| index.similarity_search(query, k) | 执行相似度检索，返回最相关的 k 个文档片段 |
| @tool | 将函数封装为 LangChain 工具，供 Agent 调用 |
| create_react_agent(llm, tools) | 创建内置推理-行动循环的 ReAct Agent |
