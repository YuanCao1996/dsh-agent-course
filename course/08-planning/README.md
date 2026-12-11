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

## 小结

规划的核心是**阶段边界、事实依据、过期机制**，不是计划文本的长度。
