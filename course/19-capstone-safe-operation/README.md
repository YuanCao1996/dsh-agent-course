# 19 Capstone：从建议到安全操作

## 本章要回答什么

- 如何把前面所有模块组合成一个安全的游戏 Agent？
- L0→L1→L2 的能力升级门槛是什么？
- 哪些能力可以自动化，哪些必须人工确认？
- 如何评估“从建议到操作”的收益与风险？

## 目标架构

```mermaid
flowchart TB
  O[Observer] --> S[State]
  S --> P[Planner]
  P --> D[Action DSL]
  D --> V[Safety validator]
  V --> X[Fixture executor]
  X --> F[Feedback]
  F --> S
  S --> H[Human review]
  H --> P
```

## 能力分级

| 级别 | 能力 | 允许环境 |
|---|---|---|
| L0 | 只出建议 | 真实对局（只读） |
| L1 | 建议 + 人工确认后执行单步 | fixture |
| L2 | 宏观技能序列（购买/回城/标记） | fixture |
| L3 | 短时战斗微操 | fixture + 严格评测 |
| L4 | 全自动对局 | 不做 |

![Capstone：L0-L4 能力阶梯与安全闸门](../../assets/media/diagrams/chapters/19-capstone-safe-operation.gif)

*图：L0-L4 能力阶梯，本项目停在 L0；每升一级都要补对应的安全闸门。*

### 一条 Capstone trace

| 阶段 | 发生什么 | 验收 |
|---|---|---|
| 1. 观察 | 采集 LCU/Live/截图 | 状态完整、matchId 正确 |
| 2. 决策 | 阶段路由 + 建议 | 建议有依据、可过期 |
| 3. 动作 DSL | 生成结构化动作 | schema/白名单/范围通过 |
| 4. 安全校验 | 权限/风险/人工确认 | 高风险不放行 |
| 5. fixture 执行 | 单步动作 | 成功/失败/回滚可记录 |
| 6. 反馈 | 新状态/结果 | 动作真的改变了状态 |
| 7. 评测/复盘 | 回放、指标、审计 | 能定位失败层 |

### 能力升级门槛

| 升级 | 必须补齐 | 退出条件 |
|---|---|---|
| L0 建议 | 数据/上下文/评测 | 有效建议率达标 |
| L0→L1 | Action DSL、审批、急停 | fixture 单步成功 + 人工确认 |
| L1→L2 | 技能序列、回滚、预算 | 宏观技能可复现、可撤销 |
| L2→L3 | 战斗微操、严格评测 | 短时决策稳定、误操作可控 |
| L4 | 全自动 | **不做** |

升级不是“功能做完”，而是“失败也可控”。

### 收益/风险评估

| 维度 | 问题 |
|---|---|
| 用户收益 | 建议/操作是否真的更快、更准 |
| 失败成本 | 误操作是否可逆、影响范围 |
| 可验证性 | 能否离线回放/线上观测 |
| 合规 | 是否越过游戏/平台规则 |
| 维护成本 | 版本、技能、评测的长期负担 |

### 安全闸门与回滚

- 全局急停：停止模型、工具、执行；
- 单步确认：高风险动作必须人工批准；
- 幂等/回滚：写操作可撤销或补偿；
- 预算：步数/时间/token 上限；
- 审计：动作、参数、结果、trace 可追溯。

### Capstone 验收清单

- [ ] 数据可复现（录制/回放）
- [ ] 建议有依据、可过期
- [ ] Action DSL schema + 白名单
- [ ] fixture 单步可执行
- [ ] 急停/预算/人工接管有效
- [ ] 回放/截图/指标齐全
- [ ] 失败可回滚、可审计

### 指标

有效建议率、动作成功率、误操作率、回滚率、急停响应时间、p95 延迟、单位成本、失败归因覆盖率。

## 参考文献

- [Voyager](https://arxiv.org/abs/2305.16291)（2023-05）
- [Cradle](https://arxiv.org/abs/2403.03186)（2024-03）
- [12-Factor Agents](https://github.com/humanlayer/12-factor-agents)（约 28k star）
- [LOLPlay](https://export.arxiv.org/pdf/2611.03685)（2026-11）
- [EAgent](https://arxiv.org/abs/2410.07166)（2024-10）

## 高赞开源项目

| 项目 | Star | 可借鉴点 |
|---|---:|---|
| [MineDojo/Voyager](https://github.com/MineDojo/Voyager) | 约 7.3k | 技能库/课程/记忆 |
| [BAAI-Agents/Cradle](https://github.com/BAAI-Agents/Cradle) | 约 2.6k | 通用电脑控制闭环 |
| [NanmiCoder/dsh-agent-teams](https://github.com/NanmiCoder/dsh-agent-teams) | 约 3.2k | DSH 插件/多 Agent 工程 |
| [answers111/LOLPlay](https://github.com/answers111/LOLPlay) | 约 15 | LoL 任务与评测 |

## 本项目怎么做

金宝当前停在 **L0：只出建议**。

Capstone 的安全路径：

1. 采集/状态/记忆；
2. 建议 + 依据；
3. fixture 内的 Action DSL；
4. 离线回放评测；
5. 人工确认后执行单步；
6. 再评估是否值得扩展到宏观技能。

### 里程碑表

| 里程碑 | 验收 |
|---|---|
| M1 数据可复现 | 录制/回放校验通过 |
| M2 建议可评测 | offer/pick/phase 断言 |
| M3 动作可校验 | DSL schema + 白名单 |
| M4 fixture 可执行 | 单步动作成功/失败可记录 |
| M5 安全可停止 | 急停/预算/人工接管 |

## 相关工作：Lumine 2 与安全操作分级

Lumine 2 证明了端到端游戏 Agent 的能力上限，也暴露了 OS 级输入的安全问题。它适合作为 Capstone 的“能力对照”，而不是操作模板。

本项目的 Capstone 仍停在 L0（只出建议）和 fixture 内验证；如果要向 L1/L2 扩展，应先补齐动作校验、人工确认、急停和审计。

- [Lumine 2 案例拆解](https://yuancao1996.github.io/dsh-agent-course/lumine2-case-study.html)

## 踩过的坑

- 先做操作、后做评测：无法判断动作是否真的更好。
- 把“能点”当成“能赢”：局部动作成功不等于策略正确。
- 忽略合规：真实客户端自动操作风险极高。
- 没有回滚和人工接管，出错只能重启。
- 一次做完所有能力：无法定位失败层。

## 科研延伸：Lumine 2：长程 AAA 游戏的双时间尺度

> 论文：**Lumine 2: An Open Generalist Agent for Completing Full-Length AAA Games（arXiv 2026）**，[原文](https://arxiv.org/abs/2612.02332)。
>
> **核心发现**：从原始像素到键鼠动作，结合 24 秒近期历史和多分钟情节记忆，在 30+ 款游戏和完整 AAA 游戏上取得长程进展。
>
> **与本章的关系**：本章的 L0-L4 与安全闸门是工程边界；Lumine 2 展示了能力上限，也提醒实时记忆与动作延迟的代价。
>
> **可继续研究**：研究“建议有效期”与双时间尺度记忆的结合：短期保动作，长期保目标。
>
> 精读图与 22 章论文地图：[科研前沿索引](../appendices/research-frontier.md)。

## 面试题：设计一个实时游戏 Agent，如何同时满足延迟、安全和可降级？

> 来源：[淘天 Agent 延迟优化](https://github.com/yuyouyu32/llm-interview)、[腾讯 Deep Research 系统设计](https://github.com/yuyouyu32/llm-interview)、[阿里云 Agent 65 题](https://developer.aliyun.com/article/1739618)。

**题目**：玩家事件发生到建议出现只有十几秒，模型可能跑 30 秒；系统怎么设计？

**答题框架图**

```mermaid
flowchart LR
  A["先给结论"] --> B["画机制"] --> C["落到项目"] --> D["讲权衡"]
```

**答题骨架**

1. **先给结论**：先算 deadline，再选执行路径；深度分析、快速分析、丢弃三档，配合缓存、并行工具、超时/降级和背压。
2. **画机制**：对照本章图，L0-L4 能力阶梯；本项目停在 L0“只出建议”，每升一级都要补动作校验、人工确认、急停和审计。
3. **落到本项目**：调度器按剩余窗口和 EWMA 估算选择 deep/fast/drop；推塔 15 秒、出装 90 秒；并发时按账号/对局隔离状态，模型可共享、状态不能串。
4. **讲权衡**：低延迟可能牺牲分析深度；高准确率可能错过窗口。要有 p95 到达时间、过期率、重复率、成本等指标，并明确“秒数是调度参数，不是对玩家的承诺”。

**面试官追问**：为什么不做全自动？  
**答**：能力越强越需要边界；真实客户端自动操作有账号/合规/误操作风险，L4 明确不做，先把 L0 的建议质量和可验证性做好。

**追问 2：怎么证明 L1 比 L0 更好？**  
**答**：先定义可验证目标（建议采纳/单步动作成功率/误操作率），在 fixture 回放里对比 L0 与 L1；再小流量线上验证。若没有明确收益或失败不可控，就停在 L0。

> 完整题目与来源：[面试题索引](../appendices/interview-questions.md)。

## 小结

Capstone 的目标不是“全自动打 LoL”，而是**在可控 fixture 中建立可验证、可停止、可审计的 Agent 操作闭环**。
