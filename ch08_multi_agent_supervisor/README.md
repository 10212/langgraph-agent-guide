# Ch08 - Multi-Agent：Supervisor 模式

## 核心概念

**Supervisor 模式**是多 Agent 协作中最经典的架构之一。一个 Supervisor Agent 充当"调度中心"，负责理解用户意图并将任务分发给合适的 Worker Agent 执行。每个 Worker 专注于自己的领域，执行完毕后将结果交回 Supervisor，由 Supervisor 汇总后返回给用户。

这种模式的核心优势在于**职责分离**：Supervisor 只做路由决策，不需要亲自处理具体任务；每个 Worker 只关心自己的专业领域，Prompt 更加聚焦，输出质量更高。同时，新增 Worker 只需在 Supervisor 的路由逻辑中注册即可，扩展性好。

在 LangGraph 中，Supervisor 模式通过**条件边（conditional edge）**实现路由。Supervisor 节点调用 LLM 分析当前对话，输出下一个应执行的 Worker 名称；router 函数读取该字段，决定图的下一条边指向哪个节点。Worker 执行完毕后，通过固定边回到 Supervisor，形成循环，直到 Supervisor 判断任务完成并路由到 END。

## 运行方式

```bash
cd ch08_multi_agent_supervisor
python main.py
```

确保项目根目录下有 `.env` 文件并配置了 `OPENAI_API_KEY`。

## 预期输出

``
===== 测试 1：数学计算请求 =====
用户: 123 乘以 456 等于多少？再减去 1000 呢？
Supervisor 路由 -> math_worker
math_worker 结果: 123 × 456 = 56088，56088 - 1000 = 55088
Supervisor 汇总: 123 乘以 456 等于 56088，再减去 1000 等于 55088。

===== 测试 2：翻译请求 =====
用户: 请把"人工智能正在改变世界"翻译成英文
Supervisor 路由 -> translate_worker
translate_worker 结果: Artificial intelligence is changing the world.
Supervisor 汇总: "人工智能正在改变世界"的英文翻译为：Artificial intelligence is changing the world.

===== 测试 3：代码生成请求 =====
用户: 写一个 Python 函数，判断一个字符串是否是回文
Supervisor 路由 -> code_worker
code_worker 结果: def is_palindrome(s): return s == s[::-1]
Supervisor 汇总: 以下是判断回文字符串的 Python 函数：def is_palindrome(s): return s == s[::-1]
``

## 关键 API

| API | 说明 |
|-----|------|
| `StateGraph(AgentState)` | 定义图的状态结构 |
| `add_messages` | 消息列表的 reducer，自动追加新消息 |
| `graph.add_conditional_edges()` | 添加条件边，根据函数返回值决定路由目标 |
| `graph.add_edge()` | 添加固定边，Worker 执行完回到 Supervisor |
| `CompiledGraph.invoke()` | 运行编译后的图 |

## 架构图

```mermaid
graph TD
    START([START]) --> supervisor
    supervisor -->|router| math_worker
    supervisor -->|router| translate_worker
    supervisor -->|router| code_worker
    supervisor -->|router| END([END])
    math_worker --> supervisor
    translate_worker --> supervisor
    code_worker --> supervisor

    style supervisor fill:#f9f,stroke:#333
    style math_worker fill:#bbf,stroke:#333
    style translate_worker fill:#bfb,stroke:#333
    style code_worker fill:#fbf,stroke:#333
```