# Ch06 - Human-in-the-Loop

## 核心概念

**Human-in-the-Loop**（人在环中）是指让人类介入 Agent 的决策流程，对关键操作进行审核或修改。在实际应用中，Agent 可能执行不可逆操作（如发送邮件、删除数据），我们希望在执行前由人工确认，避免错误造成损失。

LangGraph 通过 **Breakpoint**（断点）机制实现人在环中。编译图时指定 `interrupt_before=["tools"]`，图会在执行 tools 节点之前暂停，等待人工审核。此时可以通过 `graph.get_state(config)` 查看当前状态中的 pending tool_calls，审核后可以选择：**批准**（直接 `invoke(None, config)` 继续）或**修改**（通过 `update_state` 修改参数后继续）。

这种暂停-审核-继续的模式非常灵活：既可以实现简单的是/否审批，也可以让人类修改工具参数后再执行。断点本质上是 checkpoint 的特殊状态，配合 `MemorySaver` 使用，暂停时的所有信息都被持久化，不会丢失。

## 运行方式

```bash
python main.py
```

确保项目根目录有 `.env` 文件并配置了 `OPENAI_API_KEY`。

## 预期输出

```
========== Human-in-the-Loop 演示 ==========

--- 第一次 invoke：发送问题 ---
问题: 北京天气如何？

--- 图已暂停！等待人工审核 ---
暂停原因: interrupt_before=["tools"]
当前节点: 即将进入 tools 节点

Pending tool_calls:
  工具: get_weather
  参数: {'city': '北京'}
  ID: call_xxxxx

--- 模拟人工审核：批准执行 ---

--- 第二次 invoke(None, config)：继续执行 ---

最终回答: 北京今天晴天，气温25°C。

========== 流程总结 ==========
1. invoke 发送问题 → 图在 tools 节点前暂停
2. get_state 查看 pending tool_calls → 人工审核
3. invoke(None, config) → 继续执行，获得最终结果
```

## 关键 API

| API | 说明 |
|-----|------|
| `MemorySaver()` | 内存检查点存储，用于持久化状态 |
| `compile(interrupt_before=["tools"])` | 编译时设置断点，在 tools 节点前暂停 |
| `graph.get_state(config)` | 获取当前图状态快照 |
| `snapshot.next` | 查看下一步要执行的节点（暂停时非空） |
| `snapshot.values` | 查看当前状态中的消息列表 |
| `graph.invoke(None, config)` | 传 None 继续暂停的图执行 |
| `graph.update_state(config, values)` | 修改暂停状态中的数据后继续 |

## 架构图

```mermaid
graph TD
    START([开始]) --> agent[Agent 节点]
    agent -->|有 tool_calls| BREAK{{⏸ 断点<br/>interrupt_before}}
    BREAK -->|人工批准| tools[Tools 节点]
    BREAK -->|人工修改| update[update_state<br/>修改参数]
    update --> tools
    agent -->|无 tool_calls| END([结束])
    tools --> agent

    style BREAK fill:#FAAD14,color:#000
    style agent fill:#4A90D9,color:#fff
    style tools fill:#7B68EE,color:#fff
    style update fill:#52C41A,color:#fff
    style START fill:#52C41A,color:#fff
    style END fill:#FF4D4F,color:#fff
```