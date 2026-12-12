# 20 Agent 设计模式

## 本章要回答什么

- Agent 常见的设计模式有哪些？
- 什么时候该用工作流，什么时候该用自主 Agent？
- 模式如何组合，升级门槛是什么？
- 本项目实际用了哪些模式，如何证明选型正确？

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

### 模式选型决策表

| 维度 | 倾向 Workflow | 倾向 Agent |
|---|---|---|
| 步骤 | 固定、可拆分 | 需要边做边看 |
| 工具 | 少量、确定 | 需要动态选择 |
| 输出 | 可验证、结构化 | 开放、需要探索 |
| 延迟 | 严格 | 可接受更长 |
| 风险 | 高/不可逆 | 低/可回滚 |
| 成本 | 敏感 | 可接受多次调用 |
| 评测 | 端到端可断言 | 需要轨迹/策略评估 |

### 模式组合

```text
Routing → Parallelization → Evaluator-optimizer
        ↘ Orchestrator-workers → ReAct（仅在必要时）
```

模式不是互斥的：常见组合是“路由先分流，独立子任务并行，最后 evaluator 校验”；ReAct 只留给真正需要动态探索的子任务。

### 从 Workflow 升级到 Agent 的门槛

1. 先做 Workflow 基线，记录失败样本；
2. 失败是否集中在“需要动态选择下一步/工具”；
3. 是否有评测能比较两种方案；
4. 是否有预算、终止条件和回滚；
5. 升级后用同一评测集对比，而不是只看 demo。

### 失败模式

| 失败模式 | 现象 | 处理 |
|---|---|---|
| 过度 Agent 化 | 延迟/成本上升，重复播报 | 回到 Workflow 基线 |
| 路由太细 | 状态一变就找不到阶段 | 合并类别/默认路由 |
| 没有 evaluator | 错误建议直接发布 | 加规则/模型/人工校验 |
| 模式堆叠 | 架构复杂但收益不明 | 一次只加一个模式 |
| 把 Workflow 叫 Agent | 成本/预期失真 | 明确命名与边界 |

### 模式指标

任务成功率、p95 延迟、单次成本、重复率、人工介入率、失败归因覆盖率、相对基线提升。没有基线，不要宣称“Agent 更好”。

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

## 科研延伸：Reflexion：用语言反思替代权重更新

> 论文：**Reflexion: Language Agents with Verbal Reinforcement Learning（NeurIPS 2023）**，[原文](https://arxiv.org/abs/2303.11366)。
>
> **核心发现**：让 Agent 用自然语言总结失败、存入情景记忆，在后续尝试中改进；不更新模型权重，适合工具/环境反馈明确的任务。
>
> **与本章的关系**：本章讨论 Workflow/Agent 选型；Reflexion 是“Evaluator + Memory”模式的研究原型。
>
> **可继续研究**：研究反思质量：什么时候反思会强化错误，如何用外部验证约束自我评价。
>
> 精读图与 22 章论文地图：[科研前沿索引](../appendices/research-frontier.md)。

## 面试题：什么时候用 Workflow，什么时候用 Agent？

> 来源：[Anthropic: Building effective agents](https://www.anthropic.com/research/building-effective-agents)、[字节 Agent 四面面经](https://raw.githubusercontent.com/youngyangyang04/llm-master/refs/heads/main/docs/interview/llm/20260506bytedance.md)。

**题目**：老板说“上个 Agent”，你会先问什么？

**答题框架图**

```mermaid
flowchart LR
  A["先给结论"] --> B["画机制"] --> C["落到项目"] --> D["讲权衡"]
```

**答题骨架**

1. **先给结论**：先判断任务是否需要动态决策。固定、可拆分、可验证的流程优先 Workflow；需要边做边看、工具循环、动态路径才上 Agent。
2. **画机制**：对照本章图，先问“真的需要 Agent 吗”，再在 Workflow、Agent、先不要之间选型；常见模式有 chaining、routing、parallelization、orchestrator-workers、evaluator-optimizer、ReAct。
3. **落到本项目**：金宝主链路是“固定阶段路由 + 单 Agent 生成 + 规则校验”，不是自由规划 + 多工具循环；因为对局状态变化快、建议要可解释/可去重、真实操作被限制在 fixture。
4. **讲权衡**：Agent 灵活但延迟、成本、不可预测性更高；Workflow 可控但覆盖不了开放任务。选型标准是可预测性、成本、可验证性，不是“越自主越先进”。

**面试官追问**：怎么证明不该用 Agent？  
**答**：列出固定步骤和确定性接口，用 Workflow 先跑基线；如果失败主要集中在“需要动态选择下一步”，再引入 Agent，并用同一评测集对比。

**追问 2：怎么用数据证明 Agent 比 Workflow 好？**  
**答**：同一任务集、同一模型/预算、同一评测口径下对比任务成功率、p95、成本、重复率和人工介入率；如果 Agent 只提升 demo 效果但拉高成本/不可预测性，就不算更好。

> 完整题目与来源：[面试题索引](../appendices/interview-questions.md)。

## 小结

模式选择的标准是**可预测性、成本、可验证性**，不是“越自主越先进”。
