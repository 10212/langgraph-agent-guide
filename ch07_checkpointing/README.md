# Ch07 - 持久化与检查点

## 核心概念

**Checkpoint**（检查点）是 LangGraph 实现状态持久化的核心机制。每次图的节点执行完毕后，checkpointer 会自动保存当前状态的快照。这意味着图的执行可以被中断、恢复，甚至在多次 invoke 之间保持上下文连续。

**MemorySaver** 是 LangGraph 内置的内存检查点存储，适合开发和测试。生产环境可以使用 `SqliteSaver` 或 `PostgresSaver` 等持久化存储。关键概念是 **thread_id**：同一 thread_id 下的多次 invoke 共享同一状态历史，形成连续对话；不同 thread_id 之间完全隔离，互不影响。

通过 `graph.get_state_history(config)` 可以查看某个 thread 的所有历史检查点，每个 checkpoint 都记录了当时的完整状态。这让我们能够回溯对话历史、调试图的执行过程，甚至回滚到之前的某个状态重新执行。

## 运行方式

```bash
python main.py
```

确保项目根目录有 `.env` 文件并配置了 `OPENAI_API_KEY`。

## 预期输出

```
========== 对话 1：thread-1 ==========
用户: 我叫小明
助手: 你好小明！很高兴认识你...

用户: 我叫什么名字？
助手: 你叫小明！

========== 对话 2：thread-2 ==========
用户: 我叫什么名字？
助手: 抱歉，我不知道你的名字...

========== Checkpoint 历史记录 (thread-1) ==========
Checkpoint 1:
  Step: 2
  消息数: 2
Checkpoint 2:
  Step: 4
  消息数: 4
共 2 个 checkpoint
```

## 关键 API

| API | 说明 |
|-----|------|
| `MemorySaver()` | 内存检查点存储 |
| `compile(checkpointer=memory)` | 编译图时启用检查点 |
| `config = {"configurable": {"thread_id": "..."}}` | 通过 thread_id 区分对话 |
| `graph.invoke(input, config)` | 在指定 thread 中执行 |
| `graph.get_state(config)` | 获取当前状态 |
| `graph.get_state_history(config)` | 获取所有历史检查点 |
| `checkpoint.metadata` | 检查点元数据（step、source 等） |
| `checkpoint.values` | 检查点中保存的状态值 |

## 架构图

```mermaid
graph TD
    subgraph "Thread-1 (小明对话)"
        A1[Invoke: 我叫小明] --> A2[Agent]
        A2 --> A3[Invoke: 我叫什么？]
        A3 --> A4[Agent: 你叫小明！]
    end

    subgraph "Thread-2 (新对话)"
        B1[Invoke: 我叫什么？] --> B2[Agent]
        B2 --> B3[Agent: 不知道]
    end

    CP[(MemorySaver<br/>Checkpoint 存储)]

    A2 -.->|保存 checkpoint| CP
    A4 -.->|保存 checkpoint| CP
    B3 -.->|保存 checkpoint| CP

    style CP fill:#FAAD14,color:#000
    style A2 fill:#4A90D9,color:#fff
    style A4 fill:#4A90D9,color:#fff
    style B2 fill:#4A90D9,color:#fff
    style B3 fill:#4A90D9,color:#fff
```