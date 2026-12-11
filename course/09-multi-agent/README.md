# 09 多 Agent 协作

## 本章要回答什么

- 多 Agent 什么时候值得用？
- 主 Agent、观察 Agent、执行 Agent 如何分工？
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

## 小结

多 Agent 的价值是**职责隔离与并行**，不是数量。先证明单 Agent 的瓶颈，再拆团队。
