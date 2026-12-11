# 18 离线回放与评测

## 本章要回答什么

- 如何用真实录像复现一局？
- 假 LCU/Live 和 fixture 如何协作？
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

## 小结

离线回放能证明**链路可复现、识别/决策可回归**；不能替代真实对局效果验证。
