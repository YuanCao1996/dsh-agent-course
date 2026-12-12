# 08 规划与任务分解

## 本章要回答什么

- 复杂任务如何拆成可执行的阶段？
- 什么时候该规划，什么时候该静默？
- 规划如何避免重复、过期和互相矛盾？

## 概念与问题

```mermaid
flowchart LR
  T[Trigger] --> P[Plan stage]
  P --> F[Facts]
  F --> M[Model]
  M --> V[Validity check]
  V --> O[Output]
  O --> D[Next trigger]
```

规划不是“让模型写一个很长的计划”，而是：

- 选阶段
- 选事实
- 选工具
- 选输出
- 设定过期条件

## 参考文献

- [ReAct](https://arxiv.org/abs/2210.03629)（2022-10）
- [LLM-Planner](https://arxiv.org/abs/2212.04088)（2022-12）
- [Code as Policies](https://arxiv.org/abs/2209.07753)（2022-09）
- [LangGraph](https://github.com/langchain-ai/langgraph)（约 46k star）

## 高赞开源项目

| 项目 | Star | 可借鉴点 |
|---|---:|---|
| [langchain-ai/langgraph](https://github.com/langchain-ai/langgraph) | 约 46k | 状态图、节点与条件边 |
| [microsoft/autogen](https://github.com/microsoft/autogen) | 约 62k | 多 Agent 任务编排 |
| [ysymyth/ReAct](https://github.com/ysymyth/ReAct) | 约 4.3k | 规划与观察交替 |

## 本项目怎么做

`tools/dsh-coach-server/lib/lol-coaching-plan.js` 用阶段组织计划：

- `opening`
- `purchase`
- `death`
- `postAugment`
- `coordination`
- `enemyChange`

`tools/cloud-desktop/auto-coach.mjs` 负责：

- 触发条件
- 优先级
- 去重
- validity 过期
- backpressure

### 代码片段

```js
const plan = buildLolCoachingPlan(events, current)
if (plan.skip) return
// 选择提示词、调用模型、校验回复、发布
```

### 规划陷阱表

| 问题 | 后果 | 处理 |
|---|---|---|
| 重复规划 | 一局多套矛盾出装 | 记录 prior plan，局面没变则跳过 |
| 规划过期 | 建议基于旧状态 | validity 校验 |
| 计划太细 | 模型无法执行 | 只给阶段目标与约束 |
| 计划太泛 | 播报无信息量 | 绑定事实和具体目标 |

![建议失效：看依赖指纹，不看心情](../../assets/media/diagrams/advice-invalidation.gif)

*图：手绘风失效判定。建议绑定的依赖指纹一变（新强化、装备、阶段），旧建议立即失效并重算；指纹没变则继续复用。只设 TTL、不做指纹校验，会把自相矛盾的建议留在窗口里。*

## 踩过的坑

- 每次购买都重新规划六件套，导致路线互相矛盾。
- 面板已关闭仍继续用旧候选。
- 触发频率过高，模型请求排队，建议迟到。
- 只发计划不记录状态，无法判断是否重复。

## 科研延伸：LLMCompiler：先规划 DAG，再并行调用

> 论文：**An LLM Compiler for Parallel Function Calling（ICML 2024）**，[原文](https://arxiv.org/abs/2312.04511)。
>
> **核心发现**：把函数调用拆成 Planner、Task Fetching Unit、Executor，先生成依赖图再并行执行；相对 ReAct 报告最高 3.7× 延迟下降、6.7× 成本节省、约 9% 准确率提升。
>
> **与本章的关系**：本章的阶段路由是“预定义 DAG”的简化版；LLMCompiler 说明动态 DAG 的收益与调度复杂度。
>
> **可继续研究**：研究 deadline-aware 规划：在剩余窗口内选择并行度、模型和降级路径。
>
> 精读图与 22 章论文地图：[科研前沿索引](../appendices/research-frontier.md)。

## 面试题：Plan-and-Execute 和 ReAct 有什么区别？什么时候用 DAG？

> 来源：[字节番茄小说 Agent 一面](https://raw.githubusercontent.com/youngyangyang04/llm-master/refs/heads/main/docs/interview/llm/bytedance_fanqie_agent_intern_interview.md)、[阿里云 Agent 65 题](https://developer.aliyun.com/article/1739618)。

**题目**：长任务里 ReAct 容易“只见树木不见森林”，你会怎么改？

**答题框架图**

```mermaid
flowchart LR
  A["先给结论"] --> B["画机制"] --> C["落到项目"] --> D["讲权衡"]
```

**答题骨架**

1. **先给结论**：ReAct 每步重新思考，灵活但容易漂移、Token 高；Plan-and-Execute 先出计划再执行，长任务更稳。计划不一定是 DAG，但 DAG 能把依赖、并行、重试和恢复显式化。
2. **画机制**：对照本章图，触发 → 阶段路由 → 计划 + 依赖指纹 → 校验 → 复用/重生成。
3. **落到本项目**：金宝没有做通用 DAG，而是固定阶段路由（opening/purchase/death/postAugment/...）；每个阶段有触发、去重、validity、backpressure。因为对局状态变化快，固定阶段比自由规划更可控。
4. **讲权衡**：DAG 提高并行和可恢复性，但计划/调度/状态管理更复杂；简单任务上 Plan-and-Execute 可能多一次模型调用，不划算。

**面试官追问**：计划执行到一半发现错了怎么办？  
**答**：只重规划受影响的子图，保留已完成节点的 checkpoint；不要让整个任务从头再来。

> 完整题目与来源：[面试题索引](../appendices/interview-questions.md)。

## 小结

规划的核心是**阶段边界、事实依据、过期机制**，不是计划文本的长度。
