# 06 上下文工程

## 本章要回答什么

- 上下文里到底该放什么、不该放什么？
- 结构化上下文和“把日志全塞进去”有什么区别？
- 上下文预算怎么分配，超预算时先裁什么？
- 上下文如何构造、验证失效？
- 超长上下文为什么会被拒绝或变慢？

## 概念与问题

Context 是本轮送给模型的全部信息，不等于永久记忆。上下文工程的核心是**取舍**：

```mermaid
flowchart LR
  S[State] --> C[Compact facts]
  E[Events] --> W[Window]
  K[Knowledge] --> R[Retrieved rows]
  C --> P[Prompt]
  W --> P
  R --> P
  P --> M[Model]
```

常见组成：

| 组成 | 放什么 | 不放什么 |
|---|---|---|
| 系统提示 | 角色、规则、边界 | 具体对局流水账 |
| 当前事实 | 英雄、装备、强化、敌人 | 全部历史日志 |
| 事件窗口 | 最近关键事件 | 所有击杀/购买 |
| 知识 | 与当前问题相关的资料 | 整本攻略 |

### 一段上下文构造 trace

| 阶段 | 发生什么 | 检查 |
|---|---|---|
| 1. State | `game-memory` 提供当前对局状态 | 字段是否完整、是否属于当前 match |
| 2. Facts | `cloud-agent` 选取本轮需要的事实 | 候选/已拥有是否分开 |
| 3. Compact | 按阶段裁剪事件、敌人、观察 | 是否保留触发原因 |
| 4. Budget fit | `fitPromptBudget` 按 token 预算继续裁剪 | 是否给输出留了空间 |
| 5. Prompt | 系统规则 + 事实 + 任务 + 输出格式 | 规则没有被裁掉 |
| 6. Validity | 记录证据版本；状态变化后旧回复失效 | 过期建议不能复用 |

### 预算：先留输出，再分输入

一个常见错误是只算“输入多少 token”，忘了模型还要输出。示意分配（具体比例按模型窗口和任务调整）：

| 区域 | 建议占比 | 内容 |
|---|---:|---|
| 系统规则 | 10–15% | 角色、安全边界、输出格式 |
| 当前事实 | 20–25% | 阶段、英雄、装备、已拥有强化 |
| 事件窗口 | 10–15% | 最近关键事件、触发原因 |
| 知识/RAG | 20–30% | 与当前问题相关的资料 |
| 输出预留 | 20–30% | 回复、工具参数、重试空间 |

本项目的硬约束是 7,800 / 8,000；**8,000 是窗口，不是可用的输入预算**。超过网关限制不是“模型慢”，而是请求可能直接被拒绝。

### 超预算时的裁剪顺序

| 优先级 | 内容 | 处理 |
|---|---|---|
| 1 | 安全规则、输出格式 | **永不裁** |
| 2 | 当前事实（stage/hero/owned） | 只保留当前阶段必需字段 |
| 3 | 触发原因、最近关键事件 | 保留最近 N 条，其他摘要 |
| 4 | 知识/RAG | 缩小 top-k、换更短片段 |
| 5 | 历史事件、旧对话 | 摘要或丢弃 |
| 6 | 输出预留 | 不能为省输入牺牲输出 |

原则：**先裁“可以重新检索/重新计算”的内容，最后才裁“当前决策必需”的事实。**

### 上下文质量指标

| 指标 | 回答什么问题 |
|---|---|
| 证据相关性 | 送进去的内容是否和本轮任务相关 |
| 证据覆盖率 | 决策需要的关键事实是否都在 |
| 冲突率 | 同一事实是否有多个矛盾版本 |
| 过期率 | 是否引用了旧版本/旧对局 |
| 截断率 | 多少请求触发裁剪/分页 |
| 超限拒绝率 | 多少请求被网关拒绝 |
| token / p95 延迟 | 上下文策略的成本 |

只盯 token 数不够：上下文变短但关键证据丢了，任务成功率会下降。

### 常见失败模式

| 失败模式 | 现象 | 处理 |
|---|---|---|
| Lost in the Middle | 关键事实在长上下文中间被忽略 | 关键事实放前部/重复强调 |
| 过度裁剪 | 省了 token，但建议缺依据 | 阶段任务定义“必须保留字段” |
| 事实冲突 | 新旧装备/强化同时出现 | 版本/时间戳/来源裁决 |
| 过期上下文 | 状态已变，模型还在答旧问题 | validity + 失效重算 |
| 注入内容 | 检索结果里混入指令 | 数据/指令分层，见第 12 章 |
| token 估算错误 | 实际请求超限 | 用真实 tokenizer，留安全余量 |

## 参考文献

- [Lost in the Middle: How Language Models Use Long Contexts](https://arxiv.org/abs/2307.03172)（2023-07）
- [12-Factor Agents](https://github.com/humanlayer/12-factor-agents)（约 28k star，事实 2024/2025）
- [Anthropic: Building effective agents](https://www.anthropic.com/research/building-effective-agents)（2024-12）

## 高赞开源项目

| 项目 | Star | 可借鉴点 |
|---|---:|---|
| [humanlayer/12-factor-agents](https://github.com/humanlayer/12-factor-agents) | 约 28k | 把上下文、工具、人类审批拆成工程原则 |
| [langchain-ai/langgraph](https://github.com/langchain-ai/langgraph) | 约 46k | 状态图与上下文传递 |
| [microsoft/ai-agents-for-beginners](https://github.com/microsoft/ai-agents-for-beginners) | 约 82k | context engineering 课程章节 |

## 本项目怎么做

`tools/cloud-desktop/cloud-agent.mjs` 不是把原始日志发出去，而是构造：

- `current_match_state`
- `equipment_decision`
- `client_context`
- `facts`

`tools/dsh-coach-server/lib/lol-coaching-plan.js` 再把事实压成 `compact`：

```js
const compact = {
  ...facts,
  recentEvents: (facts.recentEvents ?? []).slice(-6),
  triggeringObservations: (facts.triggeringObservations ?? []).slice(-3),
  enemies: (facts.enemies ?? []).slice(0, 5),
}
```

### 上下文预算

`auto-coach.mjs` 使用 `fitPromptBudget` 和阶段裁剪，避免 prompt 超过网关限制。超限不是“模型慢”，而是请求可能直接被拒绝。

![上下文工程：从全塞进去到预算内裁剪](../../assets/media/diagrams/chapters/06-context-engineering.gif)

*图：上下文从原始日志逐层裁成 facts、compact 和 prompt；预算 7,800/8,000 是硬约束。*

## 相关工作：Lumine 2 的 SASH

Lumine 2 的 SASH 把上下文分成两个时间尺度：

- 最近 24 秒的帧：保证动作连续性；
- 最多 15 个 reasoning episode：保证长程目标不丢；
- 在 128K context 内组合。

这给本项目的提示是：上下文不一定要“更多”，而是要**按时间尺度分层**。金宝目前按事实字段裁剪，还没有把“阶段推理摘要”作为独立上下文层。

- [Lumine 2 案例拆解](https://yuancao1996.github.io/dsh-agent-course/lumine2-case-study.html)

## 踩过的坑

- 把所有对局日志塞进 prompt：延迟上升，关键事实被淹没。
- 候选强化和已拥有强化没分开：模型会误判。
- 敌方装备缺失时，模型容易编造威胁；应显式标记“未知”。
- 只做长度裁剪不做字段裁剪：保留了很多无关事件，仍会超限。
- 上下文变化后继续使用旧回复：需要 validity 校验。

## 代码/表格

| 上下文层 | 本项目的载体 |
|---|---|
| 本轮事实 | `current_match_state` |
| 出装事实 | `equipment_decision` |
| 历史事件 | `game-memory.js` + event window |
| 知识 | 本地知识快照 + 搜索工具 |
| 规则 | 系统提示 + 阶段任务 |

## 科研延伸：上下文工程：从提示词到系统

> 论文：**A Survey of Context Engineering for Large Language Models（arXiv 2025）**，[原文](https://arxiv.org/abs/2507.13334)。
>
> **核心发现**：把上下文拆成指令、知识、工具、记忆、状态等组件，系统梳理检索、压缩、编排与失效模式。
>
> **与本章的关系**：本章的预算漏斗（日志→facts→compact→prompt）是上下文工程的一个实例；综述提供更完整的分类。
>
> **可继续研究**：研究上下文质量的度量：相关性、覆盖度、冲突率、过期率，而不只是 token 数。
>
> 精读图与 22 章论文地图：[科研前沿索引](../appendices/research-frontier.md)。

## 面试题：上下文窗口有限，如何避免“上下文腐化”？

> 来源：[字节 Agent 四面面经](https://raw.githubusercontent.com/youngyangyang04/llm-master/refs/heads/main/docs/interview/llm/20260506bytedance.md)、[阿里云 Agent 65 题](https://developer.aliyun.com/article/1739618)。

**题目**：把更多历史塞进窗口，效果反而变差，为什么？你会怎么设计上下文？

**答题框架图**

```mermaid
flowchart LR
  A["先给结论"] --> B["画机制"] --> C["落到项目"] --> D["讲权衡"]
```

**答题骨架**

1. **先给结论**：上下文不是越多越好。无关内容会稀释注意力，出现 Lost in the Middle；要按“本轮任务需要什么证据”做字段裁剪，而不是只做长度截断。
2. **画机制**：对照本章图，原始日志 → 字段裁剪 → `compact` → prompt；预算 7,800/8,000 是硬约束。
3. **落到本项目**：`cloud-agent` 只传 `current_match_state`、`equipment_decision`、`client_context`、`facts`；`compact` 只留最近 6 条事件、3 条触发观察、最多 5 个敌人。候选与已拥有强化分开，未知显式标记。
4. **讲权衡**：裁得越狠越省 token，但可能丢关键证据；阶段任务决定哪些事实必须保留。还要在上下文变化后做 validity 校验，旧回复不能直接复用。

**面试官追问**：怎么衡量上下文策略有效？  
**答**：看任务准确率、引用证据命中率、超限拒绝率、p95 延迟和成本；不能只看“prompt 变短了”。

**追问 2：上下文里两个事实冲突怎么办？**  
**答**：按来源权威性、时间戳/版本、置信度和显式确认裁决；无法裁决时标记 `unknown` 并让模型不要猜。关键事实以当前外部数据为准，旧记忆只能当线索。

> 完整题目与来源：[面试题索引](../appendices/interview-questions.md)。

## 小结

上下文工程不是“更长”，而是**更相关、更结构化、更可验证**。
