# 09 多 Agent 协作

## 本章要回答什么

- 多 Agent 什么时候值得用？
- 主 Agent、观察 Agent、执行 Agent 如何分工？
- 通信、共享状态和工具权限怎么设计？
- 如何控制递归、Token 预算和失败扩散？
- 多 Agent 的成本和一致性风险是什么？

## 概念与问题

```mermaid
flowchart TB
  R[Router] --> O[Observer]
  R --> C[Coach]
  R --> E[Executor]
  O --> M[Shared memory]
  C --> M
  E --> M
```

常见模式：

| 模式 | 适合 | 风险 |
|---|---|---|
| 主从 | 一个规划者 + 多个执行者 | 主 Agent 成瓶颈 |
| 分工 | 观察/规划/执行分离 | 上下文不一致 |
| 辩论 | 多方案评估 | 成本高、收敛慢 |
| 团队 | 长期协作任务 | 通信与状态复杂 |

![多 Agent：先选拓扑，再谈数量](../../assets/media/diagrams/chapters/09-multi-agent.gif)

*图：四种多 Agent 拓扑；先证明单 Agent 瓶颈，再按职责隔离或并行需求拆分。*

### 先证明单 Agent 不够

```mermaid
flowchart TD
  A["单 Agent + 工具能否完成？"] -->|能| S["不要拆多 Agent"]
  A -->|不能| B["瓶颈是上下文、职责还是并行？"]
  B -->|上下文| C["拆观察/检索子任务"]
  B -->|职责| D["Planner / Worker / Reviewer"]
  B -->|并行| E["Orchestrator + Workers"]
  C --> F["仍要版本化共享状态"]
  D --> F
  E --> F
```

拆分的收益是隔离与并行；代价是通信、上下文不一致、成本和失败面扩大。**没有单 Agent 基线，就不要声称多 Agent 更好。**

### 一条主从 trace

| 阶段 | 发生什么 | 检查 |
|---|---|---|
| 1. 主 Agent 拆任务 | 生成最小任务包 | 目标、输入、工具、预算、截止时间 |
| 2. 派发 | 子 Agent 独立上下文启动 | 不复制完整主对话 |
| 3. 执行 | 子 Agent 调工具/产出结果 | 只拿职责内工具 |
| 4. 回传 | 返回结构化结果 + 证据引用 | 不返回整段思考轨迹 |
| 5. 验收 | 主 Agent/Reviewer 检查 | 结果 schema、事实一致性 |
| 6. 合并 | 更新共享状态 | 版本号/冲突检测 |

### 通信协议的最小字段

| 字段 | 作用 |
|---|---|
| `task_id` / `parent_id` | 追踪来源与父子关系 |
| `role` | 谁能做什么 |
| `goal` | 子任务目标 |
| `inputs` | 最小必要输入/证据引用 |
| `tools` | 允许使用的工具白名单 |
| `budget` | token/步数/时间 |
| `deadline` | 超时与降级 |
| `output_schema` | 回传格式 |
| `status` | running/success/failed/timeout |

消息要可序列化、可审计；不要靠“自然语言喊话”传递关键状态。

### 角色与工具权限

| 角色 | 职责 | 工具权限 |
|---|---|---|
| Planner | 拆解、依赖、验收标准 | 只读 + 规划，不直接改状态 |
| Worker | 执行单个任务 | 职责内最小工具集 |
| Reviewer | 检查结果/测试 | 只读 + 测试，不自己改再自己判 |
| Orchestrator | 调度、预算、冲突 | 不直接执行业务动作 |

权限要在工具网关执行，不能只写在 system prompt 里。

### 预算与递归控制

- 设置**全局 token 预算**，子 Agent 从父预算中分配；
- 限制最大递归深度（例如 2），默认禁止任意递归；
- 子 Agent 只返回摘要 + 证据引用，不回传完整轨迹；
- 工具结果分页/截断，预算到阈值后禁止继续派生；
- 记录祖先链，防止 A→B→A 的循环调用。

### 失败分类（MAST）

| 类别 | 典型问题 | 工程动作 |
|---|---|---|
| 系统设计 | 角色、流程、终止条件不清 | 重设拓扑与验收标准 |
| 智能体间错位 | 信息隐瞒、忽略输入、任务偏离 | 结构化消息 + 共享状态版本 |
| 任务验证 | 过早结束、验证不足/错误 | Reviewer + 可执行检查 |

### 多 Agent 指标

- 相对单 Agent 基线的任务成功率提升；
- token/成本倍数；
- 端到端 p95 延迟；
- 通信轮数/消息大小；
- 子任务失败率与重试率；
- 冲突/覆盖/重复写入次数；
- 终止原因分布。

## 参考文献

- [AutoGen](https://arxiv.org/abs/2308.08155)（2023-08）
- [CAMEL: Communicative Agents for Software Development](https://arxiv.org/abs/2303.17760)（2023-03）
- [DSH Agent Teams](https://github.com/NanmiCoder/dsh-agent-teams)（约 3.2k star）

## 高赞开源项目

| 项目 | Star | 可借鉴点 |
|---|---:|---|
| [microsoft/autogen](https://github.com/microsoft/autogen) | 约 62k | 多 Agent 对话与工具编排 |
| [camel-ai/camel](https://github.com/camel-ai/camel) | 约 18k | 角色分工与协作协议 |
| [NanmiCoder/dsh-agent-teams](https://github.com/NanmiCoder/dsh-agent-teams) | 约 3.2k | DSH 多 Agent 插件实践 |

## 本项目怎么做

金宝目前更接近**单主 Agent + 多个专用任务**，不是完整的多 Agent 团队：

- `cloud-agent.mjs`：云端 Agent 上下文
- `local-agent.mjs`：本地模型 Agent
- `audience-task-agent.mjs`：观众任务
- `agent-activity`：过程展示与活动记录
- `auto-coach.mjs`：主教练调度

### 可以怎么拆

```text
观察 Agent：采集 + 识别
教练 Agent：出建议
执行 Agent：仅 fixture 内执行
评审 Agent：离线评估
```

## 踩过的坑

- 多个 Agent 同时写同一份状态，互相覆盖。
- 共享上下文没有版本号，读到旧状态。
- 每个 Agent 都调用模型，成本线性上升。
- 没有停止条件，Agent 之间互相触发。
- 为了“多 Agent”而多 Agent，简单任务反而更慢。

## 科研延伸：MAST：多 Agent 失败的分类学

> 论文：**Why Do Multi-Agent LLM Systems Fail?（NeurIPS 2025 D&B）**，[原文](https://arxiv.org/abs/2503.13657)。
>
> **核心发现**：分析 1600+ 条执行轨迹，提出 14 种失败模式、3 个类别（系统设计、智能体间错位、任务验证）；报告 41%–86.7% 的失败率，强调很多问题需要结构性重设计。
>
> **与本章的关系**：本章讨论主从/分工/辩论/团队，MAST 正好回答“为什么多 Agent 经常不划算”。
>
> **可继续研究**：把 MAST 扩展为运行时失败检测器，或比较“加 Reviewer”与“改通信协议”的收益。
>
> 精读图与 22 章论文地图：[科研前沿索引](../appendices/research-frontier.md)。

## 面试题：多 Agent 主从架构如何设计通信、异常和 Token 预算？

> 来源：[字节 Agent 四面面经](https://raw.githubusercontent.com/youngyangyang04/llm-master/refs/heads/main/docs/interview/llm/20260506bytedance.md)、[字节番茄 Agent 一面](https://raw.githubusercontent.com/youngyangyang04/llm-master/refs/heads/main/docs/interview/llm/bytedance_fanqie_agent_intern_interview.md)。

**题目**：主 Agent 拆任务给子 Agent，怎么保证不超时、不重复、不把 Token 烧光？

**答题框架图**

```mermaid
flowchart LR
  A["先给结论"] --> B["画机制"] --> C["落到项目"] --> D["讲权衡"]
```

**答题骨架**

1. **先给结论**：主 Agent 只做编排与验收，子 Agent 只拿最小任务包；用消息/事件解耦，超时、重试、降级、结果校验缺一不可。
2. **画机制**：对照本章图，主从、分工、辩论、团队四种拓扑；先证明单 Agent 瓶颈，再拆团队。
3. **落到本项目**：金宝目前是“单主 Agent + 多个专用任务”（云端/本地/观众任务/教练调度），不是完整多 Agent 团队；共享状态要带版本，避免多个 Agent 互相覆盖。
4. **讲权衡**：多 Agent 的收益是职责隔离与并行，成本是通信、上下文不一致和 Token 线性上升；子 Agent 默认禁止无限递归，设置最大深度和全局预算。

**面试官追问**：Planner/Worker/Reviewer 工具权限一样吗？  
**答**：不一样。Planner 只读计划所需信息，Worker 按职责拿最小工具，Reviewer 只读+测试，执行层按角色鉴权，不能只靠 Prompt。

**追问 2：怎么防止子 Agent 无限递归、把 Token 烧光？**  
**答**：全局预算 + 父预算分配、最大深度、默认禁止任意递归、最小任务包、结果只回摘要和证据引用、工具输出分页/截断、预算阈值后禁止派生，并记录祖先链防环。

> 完整题目与来源：[面试题索引](../appendices/interview-questions.md)。

## 小结

多 Agent 的价值是**职责隔离与并行**，不是数量。先证明单 Agent 的瓶颈，再拆团队。
