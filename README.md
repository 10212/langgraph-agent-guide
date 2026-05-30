# LangGraph Agent 开发入门指南

基于 Python LangGraph 的渐进式 Agent 开发教程，从零到一掌握 Agent 构建能力。

## 项目简介

本项目通过 **12 个循序渐进的章节**，带你从最简单的单节点图出发，逐步掌握 LangGraph 的核心概念和实战能力。每一章聚焦一个主题，代码可独立运行，配有中文概念讲解和预期输出。

> 难度曲线：入门 ████████░░░░░░░░ 进阶 → 高级 → 实战

## 快速开始

### 1. 安装依赖

```bash
cd langgraph-agent-guide
pip install -r requirements.txt
```

### 2. 配置 API Key

```bash
cp .env.example .env
# 编辑 .env，填入你的 OpenAI API Key
# OPENAI_API_KEY=sk-your-key-here
```

### 3. 运行任意章节

```bash
cd ch01_hello_langgraph
python main.py
```

默认使用 `gpt-4o-mini` 模型，可在 `.env` 中通过 `OPENAI_MODEL` 覆盖。

## 章节目录

### 基础篇

| 章节 | 主题 | 核心概念 |
|------|------|----------|
| [Ch01](ch01_hello_langgraph/) | Hello LangGraph | Graph、Node、Edge、StateGraph |
| [Ch02](ch02_state_management/) | State 管理 | TypedDict、Annotated、Reducer、MessagesState |
| [Ch03](ch03_conditional_routing/) | 条件路由 | Conditional Edge、add_conditional_edges() |
| [Ch04](ch04_tool_calling/) | Tool Calling | @tool、bind_tools、ToolMessage |

### 进阶篇

| 章节 | 主题 | 核心概念 |
|------|------|----------|
| [Ch05](ch05_react_agent/) | ReAct Agent | ReAct 循环、should_continue、create_react_agent |
| [Ch06](ch06_human_in_loop/) | Human-in-the-Loop | Breakpoint、interrupt_before、get_state |
| [Ch07](ch07_checkpointing/) | 持久化与检查点 | MemorySaver、thread_id、checkpoint 历史 |

### 高级篇

| 章节 | 主题 | 核心概念 |
|------|------|----------|
| [Ch08](ch08_multi_agent_supervisor/) | Multi-Agent Supervisor | Supervisor 模式、任务分发 |
| [Ch09](ch09_multi_agent_parallel/) | Multi-Agent 并行 | Send() API、Fan-out/Fan-in |
| [Ch10](ch10_subgraph_mapreduce/) | 子图与 MapReduce | Subgraph、状态映射、MapReduce |

### 实战篇

| 章节 | 主题 | 核心概念 |
|------|------|----------|
| [Ch11](ch11_streaming/) | 流式输出 | stream_mode、astream_events、Token 流 |
| [Ch12](ch12_rag_agent/) | RAG Agent | 文档检索、向量索引、RAG + Agent |

## 章节关系图

```mermaid
graph TD
    Ch01[Ch01 Hello LangGraph] --> Ch02[Ch02 State 管理]
    Ch02 --> Ch03[Ch03 条件路由]
    Ch03 --> Ch04[Ch04 Tool Calling]
    Ch04 --> Ch05[Ch05 ReAct Agent]
    Ch05 --> Ch06[Ch06 Human-in-the-Loop]
    Ch05 --> Ch07[Ch07 持久化与检查点]
    Ch05 --> Ch08[Ch08 Supervisor 模式]
    Ch05 --> Ch09[Ch09 并行模式]
    Ch08 --> Ch10[Ch10 子图 MapReduce]
    Ch09 --> Ch10
    Ch05 --> Ch11[Ch11 流式输出]
    Ch05 --> Ch12[Ch12 RAG Agent]

    style Ch01 fill:#4CAF50,color:white
    style Ch05 fill:#FF9800,color:white
    style Ch10 fill:#F44336,color:white
    style Ch12 fill:#9C27B0,color:white
```

## 项目结构

```
langgraph-agent-guide/
├── README.md                  ← 你在这里
├── requirements.txt
├── .env.example
├── shared/
│   ├── __init__.py
│   └── llm.py                 # 共享 LLM 初始化
├── ch01_hello_langgraph/
│   ├── README.md
│   └── main.py
├── ch02_state_management/
│   ├── README.md
│   └── main.py
├── ...（ch03 ~ ch11 结构同上）
└── ch12_rag_agent/
    ├── README.md
    ├── main.py
    └── sample_docs/
        └── langgraph_intro.txt
```

## 学习建议

1. **按顺序学习**：章节设计为渐进式，后面的章节依赖前面的概念
2. **动手运行**：每章代码可直接执行，修改参数观察变化
3. **阅读 README**：每章 README 包含概念讲解和 API 说明
4. **尝试修改**：改写工具、添加节点、调整路由，加深理解

## 环境要求

- Python 3.11+
- OpenAI API Key
- 依赖包见 [requirements.txt](requirements.txt)

## 许可证

MIT License
