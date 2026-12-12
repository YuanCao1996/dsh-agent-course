# 04 工具调用与 ReAct

## 本章要回答什么

- Tool 的输入输出契约怎么设计？
- Observation 如何回填给模型？
- 为什么工具调用需要终止条件和安全边界？

## 概念与问题

Tool 不是“让模型随便写代码”，而是受约束的能力：

```text
name: coach_reply
description: 提交一条教练回复
input:  { text: string }
output: { ok: boolean }
```

ReAct 循环：

```mermaid
sequenceDiagram
  participant M as Model
  participant H as Harness
  participant T as Tool
  M->>H: Thought + Action
  H->>T: 执行工具
  T-->>H: Observation
  H-->>M: 回填 Observation
```

![ReAct：思考与行动之间隔着工具契约](../../assets/media/diagrams/chapters/04-tool-use-and-react.gif)

*图：Thought → Action 之间必须经过工具契约；Observation 是工具真实返回，不是模型补写。*

## 参考文献

- [ReAct](https://arxiv.org/abs/2210.03629)（2022-10）
- [Toolformer](https://arxiv.org/abs/2302.04761)（2023-02）
- [Code as Policies](https://arxiv.org/abs/2209.07753)（2022-09）
- [anthropics/claude-cookbooks](https://github.com/anthropics/claude-cookbooks)（约 56k star，tool use 目录）

## 高赞开源项目

| 项目 | Star | 可借鉴点 |
|---|---:|---|
| [ysymyth/ReAct](https://github.com/ysymyth/ReAct) | 约 4.3k | Thought/Action/Observation 结构 |
| [langchain-ai/langgraph](https://github.com/langchain-ai/langgraph) | 约 46k | 工具节点、状态图 |
| [microsoft/autogen](https://github.com/microsoft/autogen) | 约 62k | 多 Agent 工具调用 |
| [anthropics/claude-cookbooks](https://github.com/anthropics/claude-cookbooks) | 约 56k | tool use / evals / observability 目录 |

## 本项目怎么做

金宝的工具不是直接暴露“任意鼠标坐标”，而是通过教练服务和结构化事实：

### 工具入口

`tools/dsh-coach-server/lib/index.js` 中可以看到：

- `coach_reply`：提交一条教练回复
- `coach_sessions`：查询会话
- `coach_replay` / `coach_stop_replay` / `coach_resume_replay`：回放控制

### 上下文

`tools/cloud-desktop/cloud-agent.mjs` 把游戏状态压成 `current_match_state` / `equipment_decision` / `client_context`，而不是把原始日志全部发给模型。

### 调度

`tools/cloud-desktop/auto-coach.mjs` 负责：

- 什么时候触发
- 是否已有相同建议
- 是否被 backpressure 或预算拒绝
- 发布到 `coach_broadcasts.jsonl`

### 代码片段

工具调用必须有明确的结果和清理：

```js
// 说明性片段：注册资源时返回清理函数
ctx.effect(() => {
  const dispose = registerSomething()
  return () => dispose()
})
```

## 踩过的坑

- 工具结果不校验，模型会引用不存在的装备/强化名。
- 没有输出预算，超长 prompt 会被网关 413 拒绝。
- 播报重复：同一事件触发多次，需要去重和冷却。
- 模型不区分“事实”和“候选”，会把候选强化当成已拥有。
- 只看模型回复，不看 validity/上下文有效期，会把过期建议播出去。

## 科研延伸：Toolformer：模型自学何时调用工具

> 论文：**Toolformer: Language Models Can Teach Themselves to Use Tools（NeurIPS 2023）**，[原文](https://arxiv.org/abs/2302.04761)。
>
> **核心发现**：用自监督方式让模型学习在文本中插入 API 调用，并利用调用结果降低语言建模损失；模型可决定何时调用、传什么参数。
>
> **与本章的关系**：本章强调工具契约和 Observation 回填；Toolformer 则回答“调用决策能否从数据中学到”。
>
> **可继续研究**：研究工具调用的“弃权”能力：证据不足时拒绝调用，而不是编造参数。
>
> 精读图与 22 章论文地图：[科研前沿索引](../appendices/research-frontier.md)。

## 面试题：Function Calling 的原理是什么？模型选错工具、参数出错怎么办？

> 来源：[字节 Agent 四面面经](https://raw.githubusercontent.com/youngyangyang04/llm-master/refs/heads/main/docs/interview/llm/20260506bytedance.md)、[工具调用面试指南](https://github.com/bcefghj/ai-agent-interview-guide)。

**题目**：模型并不会真的执行函数，它到底输出了什么？工程上如何保证工具调用可靠？

**答题框架图**

```mermaid
flowchart LR
  A["先给结论"] --> B["画机制"] --> C["落到项目"] --> D["讲权衡"]
```

**答题骨架**

1. **先给结论**：模型输出结构化的 `name + arguments`，宿主解析、校验、执行，再把 `tool` 结果写回；模型只负责“决定调用”，执行权在应用层。
2. **画机制**：对照本章图，Thought → Action 之间隔着一个工具契约：JSON Schema、权限、超时、错误语义；Observation 必须是真实返回。
3. **落到本项目**：金宝只暴露结构化教练/查询工具，不暴露自由 shell 或鼠标坐标；执行前做工具白名单、参数校验，失败把错误返回模型重试，高风险动作直接拒绝。
4. **讲权衡**：工具描述越模糊，误选越多；工具太多会挤占上下文，需要路由/分组。并行调用要区分读写依赖，写操作要幂等或串行。

**面试官追问**：模型编了一个不存在的工具怎么办？  
**答**：执行层只认注册表，未知工具直接拦截；同时用参数 Schema 和工具描述减少幻觉，不能假设模型永远正确。

> 完整题目与来源：[面试题索引](../appendices/interview-questions.md)。

## 小结

工具调用不是“给模型更多自由”，而是**更小的动作空间 + 更严格的输入输出契约 + 更明确的终止条件**。
