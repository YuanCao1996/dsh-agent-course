# 04 工具调用与 ReAct

## 本章要回答什么

- Tool 的输入输出契约怎么设计？
- Observation 如何回填给模型，如何避免“模型补写结果”？
- 模型选错工具、参数错误、工具报错时怎么处理？
- 并行调用、读写依赖和幂等性怎么设计？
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

### 一次工具调用的完整 trace

| 阶段 | 发生什么 | 工程检查 |
|---|---|---|
| 1. 模型提案 | 输出 `name + arguments` | 工具名是否在注册表、JSON 是否可解析 |
| 2. 宿主校验 | Schema、必填、枚举、范围、权限 | 失败时返回结构化错误，不执行副作用 |
| 3. 执行 | 超时、重试、幂等键、并发控制 | 读操作可并行，写操作要串行/幂等 |
| 4. Observation | 把真实返回、错误码、截断标记、来源写回 | 不能由模型补写；过长要截断/分页 |
| 5. 下一步 | 模型基于 Observation 继续或终止 | 连续失败、无进展、预算耗尽要停 |

一个常见错误是把“工具调用失败”包装成自然语言“已为你完成”。**失败必须作为失败回填**，否则模型会在错误事实上继续推理。

### 工具契约清单

| 字段 | 要回答的问题 | 反例 |
|---|---|---|
| `name` | 唯一、可读、动作明确 | `do_stuff` |
| `description` | 何时用、何时不用、边界是什么 | 只写“查询信息” |
| `input schema` | 类型、必填、枚举、范围、格式 | 参数全靠自然语言 |
| `output schema` | 成功/失败结构、错误码 | 只返回一段字符串 |
| `timeout` | 多久算失败，失败后怎么办 | 无限等待 |
| `idempotency` | 重试会不会重复下单/重复播报 | 没有幂等键 |
| `permissions` | 谁能调用、能碰哪些资源 | 工具自己判断权限 |
| `return policy` | 哪些字段给模型、哪些只进日志 | 把密钥/原始隐私全塞回去 |

### Observation 的四条规则

1. **真实**：Observation 只能来自工具执行结果，不能由模型或宿主“补写”。
2. **结构化**：成功/失败、错误码、可重试性、来源、时间戳尽量显式。
3. **有界**：长结果要截断、分页或摘要，并标记 `truncated: true`。
4. **可追溯**：关键结论要能回到工具名、参数和返回片段，方便回放与审计。

### 工具选错、参数错、工具报错怎么办

| 问题 | 先做什么 | 不要做什么 |
|---|---|---|
| 选错工具 | 改描述边界、做工具路由、缩小候选集 | 只加一句“请选对工具” |
| 参数缺失/格式错 | 用 Schema 校验，返回字段级错误让模型重试 | 静默补默认值 |
| 工具超时 | 设置超时、重试/降级、告诉模型“暂不可用” | 无限重试 |
| 工具返回空 | 区分“没有结果”和“调用失败” | 把空结果编成有结果 |
| 副作用重复 | 幂等键、去重、写操作串行 | 自动重试非幂等写 |
| 返回内容不可信 | 按不可信输入处理，做注入检测/隔离 | 直接把工具输出当系统指令 |

### 读写、并行与幂等

- 多个**只读**工具可以并行，但要注意后端限流和结果合并顺序；
- 写操作要么串行，要么带幂等键，避免重试造成重复副作用；
- 有依赖的调用不要并行，先做 DAG/依赖检查；
- 工具返回的顺序不等于因果关系，模型不应按“谁先返回”拼事实。

### 工具调用的指标

| 指标 | 回答什么问题 |
|---|---|
| 工具选择准确率 | 是否选对工具 |
| 参数 Schema 通过率 | 模型是否会填参数 |
| 工具成功率 / 错误率 | 工具本身是否可靠 |
| 重试率 / 降级率 | 失败恢复是否有效 |
| 单次调用 p95 延迟 | 工具是否拖慢闭环 |
| 副作用重复率 | 幂等设计是否有效 |
| Observation 截断率 | 返回是否过大、是否需要分页 |

指标要和任务成功率一起看：工具调用成功不等于任务成功。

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

**追问 2：工具返回的内容不可信，怎么处理？**  
**答**：把工具返回当**数据**，不是指令。系统指令和用户输入、工具输出要分层；高风险副作用必须经过宿主权限/审批；工具输出要做长度限制、注入检测和来源标记。

> 完整题目与来源：[面试题索引](../appendices/interview-questions.md)。

## 小结

工具调用不是“给模型更多自由”，而是**更小的动作空间 + 更严格的输入输出契约 + 更明确的终止条件**。
