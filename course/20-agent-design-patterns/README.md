# 20 Agent 设计模式

## 本章要回答什么

- Agent 常见的设计模式有哪些？
- 什么时候该用工作流，什么时候该用自主 Agent？
- 本项目实际用了哪些模式？

## 概念与问题

Agent 设计模式不是“更复杂的提示词”，而是对控制流的复用：

```mermaid
flowchart TB
  A[Prompt chaining] --> B[Routing]
  B --> C[Parallelization]
  C --> D[Orchestrator-workers]
  D --> E[Evaluator-optimizer]
```

| 模式 | 适合 | 不适合 |
|---|---|---|
| Prompt chaining | 步骤固定、可拆分 | 需要动态探索 |
| Routing | 输入类型明确 | 类别边界模糊 |
| Parallelization | 子任务独立 | 子任务强依赖 |
| Orchestrator-workers | 任务可动态拆解 | 简单单步任务 |
| Evaluator-optimizer | 有明确评价标准 | 评价成本过高 |
| ReAct | 需要边做边看 | 高风险、不可逆动作 |

**先问：这个任务真的需要 Agent 吗？** 固定流程用工作流往往更便宜、更稳定。

![设计模式：先问需不需要 Agent](../../assets/media/diagrams/chapters/20-agent-design-patterns.gif)

*图：先判断任务是否需要 Agent，再在工作流、Agent 和“先不要”之间选型。*

## 参考文献

- [Anthropic: Building effective agents](https://www.anthropic.com/research/building-effective-agents)（2024-12）
- [ReAct](https://arxiv.org/abs/2210.03629)（2022-10）
- [12-Factor Agents](https://github.com/humanlayer/12-factor-agents)（约 28k star）

## 高赞开源项目

| 项目 | Star | 可借鉴点 |
|---|---:|---|
| [langchain-ai/langgraph](https://github.com/langchain-ai/langgraph) | 约 46k | 节点、条件边、状态图 |
| [microsoft/autogen](https://github.com/microsoft/autogen) | 约 62k | 多 Agent 编排 |
| [humanlayer/12-factor-agents](https://github.com/humanlayer/12-factor-agents) | 约 28k | 工程原则与人类审批 |
| [ysymyth/ReAct](https://github.com/ysymyth/ReAct) | 约 4.3k | 推理/行动交替 |

## 本项目怎么做

金宝的主链路更接近**固定阶段路由 + 单 Agent 生成 + 规则校验**：

- `lol-coaching-plan.js`：阶段路由（opening / purchase / death / postAugment 等）
- `auto-coach.mjs`：触发、优先级、去重、validity、backpressure
- `cloud-agent.mjs` / `local-agent.mjs`：生成建议
- `overlay-state.mjs`：展示结果

没有采用“自主 Agent 自由规划 + 多工具循环”，原因是：

- 对局状态变化快，固定阶段更可控；
- 建议必须可解释、可去重；
- 真实操作被限制在 fixture。

### 选型表

| 需求 | 本项目的选择 |
|---|---|
| 阶段明确 | 工作流 + 阶段路由 |
| 需要模型判断 | 单次 Agent 调用 |
| 需要防重复 | 规则去重 |
| 需要操作 | 先不做，只在 fixture 验证 |

## 踩过的坑

- 为了“Agent 感”引入多步自主循环，结果延迟和重复播报都上升。
- 路由分类太细，状态一变化就找不到合适阶段。
- 没有 evaluator，错误建议直接播出。
- 把工作流硬说成 Agent，架构和成本都失真。

## 小结

模式选择的标准是**可预测性、成本、可验证性**，不是“越自主越先进”。
