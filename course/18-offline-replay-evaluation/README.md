# 18 离线回放与评测

## 本章要回答什么

- 如何用真实录像复现一局？
- 假 LCU/Live 和 fixture 如何协作？
- timeline 和回放报告应该包含什么？
- 如何避免回放过拟合，区分“链路通过”和“策略更好”？
- 离线回放能证明什么、不能证明什么？

## 概念与问题

```mermaid
flowchart LR
  R[Recording] --> F[Fake LCU/Live]
  F --> X[Fixture window]
  X --> P[Product]
  P --> L[Logs/report]
  L --> E[Evaluate]
```

| 组件 | 作用 |
|---|---|
| `timeline.jsonl` | LCU/Live/帧时间线 |
| fake client | 回放 LCU/Live |
| fixture | 显示真实帧 |
| collector | 真实产品采集 |
| report | offer/pick/phase/截图 |

![离线回放：录制一次，回放很多次](../../assets/media/diagrams/chapters/18-offline-replay-evaluation.gif)

*图：录制一次、回放多次；同一 timeline 驱动假 API、fixture、collector 和断言。*

### timeline 最小 schema

| 字段 | 作用 |
|---|---|
| `ts` / `seq` | 时间与顺序，防止乱序 |
| `type` | lcu/live/screenshot/event |
| `payload` | 原始数据或帧引用 |
| `match_id` / `game_id` | 防止串局 |
| `version` / `schema` | 回放兼容性 |
| `hash` | 确认两次跑的是同一实验 |

### 回放断言与报告

| 断言 | 例子 | 失败意味着 |
|---|---|---|
| 阶段断言 | `phase = InProgress` | 采集/回放时序错 |
| 候选断言 | `offer` 包含三张卡 | OCR/卡位错 |
| 选择断言 | `picked` 在候选中 | 决策/状态错 |
| UI 断言 | 悬浮窗出现文本 | 渲染/链路错 |
| 时序断言 | 建议在窗口内出现 | 调度/延迟问题 |

报告至少包含：timeline 版本/哈希、环境版本、断言通过/失败、截图 diff、耗时、失败原因。

### 离线评测指标

- 断言通过率；
- 回放确定性（同输入 N 次一致率）；
- 覆盖率（阶段/事件类型/异常分支）；
- flake rate；
- 回放耗时；
- 过期/重复建议率。

### 过拟合与 holdout

- 不要把录制集同时当训练/调参/测试集；
- 留出未见过的对局/版本/英雄组合作为 holdout；
- 做扰动测试：换分辨率、换窗口位置、抖动画帧；
- 区分“链路通过”和“策略更好”：前者是工程回归，后者需要策略指标/线上验证。

### 失败模式

| 失败模式 | 现象 | 处理 |
|---|---|---|
| 回放只覆盖 happy path | 线上异常全挂 | 补负样本/异常 timeline |
| 录制缺字段 | 敌方阵容为空 | 录制时校验完整性 |
| 旧 timeline | 代码变了但数据没变 | 记录版本/哈希，重录 |
| 断言太弱 | 只看“有输出” | 断言阶段/候选/选择/UI |
| 用回放报胜率 | 对外结论失真 | 明确边界，线上 A/B |

## 参考文献

- [Decision Transformer](https://arxiv.org/abs/2106.01345)（2021-06）
- [CQL](https://arxiv.org/abs/2006.04779)（2020-06）
- [LOLPlay](https://export.arxiv.org/pdf/2611.03685)（2026-11）

## 高赞开源项目

| 项目 | Star | 可借鉴点 |
|---|---:|---|
| [kzl/decision-transformer](https://github.com/kzl/decision-transformer) | 约 2.8k | 离线序列策略 |
| [aviralkumar2907/CQL](https://github.com/aviralkumar2907/CQL) | 约 495 | 离线 RL 基线 |
| [answers111/LOLPlay](https://github.com/answers111/LOLPlay) | 约 15 | 任务与自动评分 |

## 本项目怎么做

开发用仿真环境在仓库外 `.tmp/jinbao-sim`：

- `record-match.mjs`：录制
- `fake-client.mjs`：假 LCU/Live
- `fixture.exe`：可控窗口
- `run-sim.mjs`：collector 闭环
- `run-full.mjs`：真实 main/overlay 闭环

### 一次回放的输出

```json
{
  "ok": true,
  "offer": ["家园卫士", "炼狱龙魂", "山脉龙魂"],
  "picked": "炼狱龙魂",
  "phase": "InProgress"
}
```

## 相关工作：Lumine 2 的数据与回放

Lumine 2 公开了 8,788 小时、134 个游戏的数据，以及每步画面、thought、动作和耗时的执行日志。这类数据适合做离线分析、回放和策略学习。

本项目的离线回放是小规模、可控的 fixture 方案；Lumine 2 提供了“大规模真实游戏日志”的参照。两者都可以回答“这一步为什么这样决策”，但成本和风险不同。

- [Lumine 2 案例拆解](https://yuancao1996.github.io/dsh-agent-course/lumine2-case-study.html)

## 踩过的坑

- 录制只有 activePlayer，回放没有敌方五人。
- 假 Live 2999 与真实对局冲突。
- fixture 不在前台导致黑帧。
- 回放速度/偏移设置错误，错过卡牌窗口。
- 用回放结果声称“真实胜率提升”。

## 科研延伸：LOLPlay：实时视觉 Agent 的游戏基准

> 论文：**LOLPlay: Benchmarking Real-Time Visual Agents in League of Legends（arXiv 2026）**，[原文](https://arxiv.org/abs/2611.03685)。
>
> **核心发现**：36 个英雄任务、82 个子目标检查；最佳模型任务成功率 25.0%，高推理努力反而没有提升，部分动作在场景变化后才执行。
>
> **与本章的关系**：本章的离线回放关注“可复现”；LOLPlay 进一步指出实时性、子目标组合和动作时序必须单独评估。
>
> **可继续研究**：研究回放中的时序偏差：记录时间、推理时间和动作生效时间如何对齐。
>
> 精读图与 22 章论文地图：[科研前沿索引](../appendices/research-frontier.md)。

## 面试题：离线回放能证明什么？如何避免“用回放冒充真实效果”？

> 来源：[淘天 Agent 一面 RAG 评估](https://github.com/yuyouyu32/llm-interview)、[字节 Agent 面试](https://raw.githubusercontent.com/youngyangyang04/llm-master/refs/heads/main/docs/interview/llm/20260506bytedance.md)。

**题目**：你用录制回放跑出一组好结果，能说明线上一定有效吗？

**答题框架图**

```mermaid
flowchart LR
  A["先给结论"] --> B["画机制"] --> C["落到项目"] --> D["讲权衡"]
```

**答题骨架**

1. **先给结论**：回放能证明链路可复现、识别/决策可回归、接口时序正确；不能证明真实对局胜率或用户价值。
2. **画机制**：对照本章图，录制一次 timeline → 假 LCU/Live → fixture → collector → report；同一输入可重复跑，输出断言和截图。
3. **落到本项目**：`timeline.jsonl` 驱动 fake client 和 fixture，真实 collector/main/overlay 跑闭环；报告断言 `offer/pick/phase`，截图回归覆盖 UI。34 项测试是回归，不是效果证明。
4. **讲权衡**：回放可能过拟合录制数据，缺少真实分布；要保留 holdout、做反事实/扰动、区分“链路通过”和“策略更优”。对外表述要明确边界。

**面试官追问**：怎么证明改版更好？  
**答**：离线用固定回放做回归，线上做小流量 A/B，看端到端建议有效率、延迟、重复率和用户反馈；不能只看离线准确率。

**追问 2：回放通过但线上效果差，优先查什么？**  
**答**：先查录制/线上分布差异（版本、分辨率、英雄组合、玩家行为），再查 holdout 是否覆盖真实场景、断言是否只覆盖 happy path，最后看线上延迟/展示链路是否与回放不同。

> 完整题目与来源：[面试题索引](../appendices/interview-questions.md)。

## 小结

离线回放能证明**链路可复现、识别/决策可回归**；不能替代真实对局效果验证。
