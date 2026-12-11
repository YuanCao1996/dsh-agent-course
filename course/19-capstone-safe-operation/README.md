# 19 Capstone：从建议到安全操作

## 本章要回答什么

- 如何把前面所有模块组合成一个安全的游戏 Agent？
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

## 小结

Capstone 的目标不是“全自动打 LoL”，而是**在可控 fixture 中建立可验证、可停止、可审计的 Agent 操作闭环**。
