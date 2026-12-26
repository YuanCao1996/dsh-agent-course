# 11 评测、回归与可观测性

## 本章要回答什么

- Agent 的效果怎么量化，指标树怎么搭？
- 单元测试、真实截图回归、离线回放分别测什么？
- 一条 trace 至少记录什么，如何定位失败层？
- 出问题时如何判断是数据、模型、工具还是 UI？
- LLM-as-judge 和线上 A/B 怎么用才不误导？

## 概念与问题

```mermaid
flowchart TB
  U[Unit tests] --> R[Regression]
  R --> S[Screenshot tests]
  S --> O[Offline replay]
  O --> M[Metrics]
  M --> F[Fix]
```

| 层级 | 测什么 | 不测什么 |
|---|---|---|
| 单元测试 | 纯函数、解析、状态投影 | 真实画面 |
| 回归测试 | 关键路径不退化 | 模型质量 |
| 截图回归 | OCR/UI/采集 | 决策正确性 |
| 离线回放 | 整条链路可复现 | 真实对局胜率 |
| 线上观测 | 延迟、失败、成本 | 未定义指标 |

![评测分层：每一层只回答它能回答的问题](../../assets/media/diagrams/chapters/11-evaluation-observability.gif)

*图：评测从单元测试逐级升到线上观测；每一层只回答它能回答的问题。*

### 指标树：先一个北极星，再配 guardrail

| 层 | 指标 | 作用 |
|---|---|---|
| 北极星 | 有效建议率 / 任务成功率 | 是否真的帮到用户 |
| 质量 | Faithfulness、引用准确率、人工抽检 | 建议是否可信 |
| 可靠性 | pass^k、失败率、过期率、重复率 | 是否稳定 |
| 性能 | p50/p95/p99 延迟、超时率 | 是否及时 |
| 成本 | token/次、模型成本、检索成本 | 是否可规模化 |
| 安全 | 越权拦截、注入、敏感信息 | 是否越界 |

指标不是越多越好。先选一个北极星，再给 3–5 个 guardrail；每个指标都要能指向一个可行动的修复方向。

### 一条 trace 至少记录什么

| 字段 | 用途 |
|---|---|
| `trace_id` / `session_id` | 串起一次请求/一局 |
| `stage` / `task` | 失败发生在哪个阶段 |
| 输入摘要 | 模型看到了什么（脱敏） |
| 工具调用与结果状态 | 工具层是否失败 |
| 模型/版本/参数 | 复现条件 |
| token/延迟/成本 | 性能与预算 |
| 输出/是否展示/是否有效 | 用户是否真的看到 |
| 终止原因/错误码 | 快速归因 |

没有 trace，只能看到“最后一句不对”，无法判断是采集、上下文、模型还是 UI。

### 失败归因流程

```mermaid
flowchart TD
  F["失败样本"] --> Q1["输入/采集是否正确？"]
  Q1 -->|否| D["数据/采集层"]
  Q1 -->|是| Q2["检索/上下文是否包含证据？"]
  Q2 -->|否| C["上下文/检索层"]
  Q2 -->|是| Q3["模型是否按证据回答？"]
  Q3 -->|否| M["模型/提示层"]
  Q3 -->|是| Q4["UI/播报是否展示？"]
  Q4 -->|否| U["UI/链路层"]
  Q4 -->|是| S["验收标准/评测集问题"]
```

归因顺序要从**数据**往**模型**再往**UI**走，不要一上来就换模型。

### LLM-as-judge 的校准

- 用人工标注集校准 judge，报告一致率，不只报分数；
- 固定 judge 模型/提示/温度，避免评测漂移；
- 对位置、长度、格式偏差做对照（A/B 顺序互换）；
- judge 适合做粗筛和回归，不适合单独决定高风险结论；
- 关键指标保留人工抽检。

### SLO 与告警

| SLO | 示例 | 告警 |
|---|---|---|
| 建议到达 | p95 < 窗口预算 | 连续 N 分钟超阈值 |
| 有效率 | 有效建议率 > 目标 | 环比下降 |
| 重复率 | 重复播报率 < 阈值 | 突增 |
| 安全 | 越权/注入拦截率 | 任何漏拦都告警 |
| 成本 | 单次成本 < 预算 | 超预算/异常模型路由 |

SLO 要绑定用户可感知的结果，而不是只监控进程存活。

### 评测常见失败模式

| 失败模式 | 现象 | 处理 |
|---|---|---|
| 只测单元 | 函数过了，真实功能坏了 | 补回放/截图 |
| 只测成功 | 失败样本没进评测集 | 负样本/异常窗口 |
| 指标单一 | 准确率好但延迟/重复差 | 指标树 + guardrail |
| 评测集泄漏 | 线上好、离线也好，但是背题 | holdout/时间切分 |
| judge 偏差 | 分数高但人工不认可 | 校准 + 抽检 |
| 无 trace | 无法定位失败层 | 统一 trace schema |

### 离线回放 vs 线上 A/B

- 离线回放：可重复、便宜、适合回归和定位，但不能证明真实分布；
- 线上 A/B：真实分布和用户行为，但有流量、伦理和回滚成本；
- 正确顺序：离线回归通过 → 小流量 canary → A/B → 全量；
- 任何一层都不能替代另一层。

## 参考文献

- [OpenAI Evals](https://github.com/openai/evals)（约 20k star）
- [lm-evaluation-harness](https://github.com/EleutherAI/lm-evaluation-harness)（约 15k star）
- [Langfuse](https://github.com/langfuse/langfuse)（约 38k star）
- [AgentBench](https://arxiv.org/abs/2308.03688)（2023-08）

## 高赞开源项目

| 项目 | Star | 可借鉴点 |
|---|---:|---|
| [openai/evals](https://github.com/openai/evals) | 约 20k | 评测注册与运行框架 |
| [EleutherAI/lm-evaluation-harness](https://github.com/EleutherAI/lm-evaluation-harness) | 约 15k | 标准化模型评测 |
| [langfuse/langfuse](https://github.com/langfuse/langfuse) | 约 38k | Trace、成本、延迟观测 |
| [THUDM/AgentBench](https://github.com/THUDM/AgentBench) | 约 3.8k | 多环境 Agent 评测 |

## 本项目怎么做

- `tools/dsh-coach-server/lib/eval-capture.js`：评测数据捕获
- `tools/dsh-onboarding/overlay-state.mjs`：视图断言
- `tools/cloud-desktop/tests/`：Node 测试
- `tools/lol-companion/tests/screenshot-regression.ps1`：截图回归
- `logs/coach-timeline.jsonl` / `agent-activity.jsonl`：运行时观测

### 本项目测试命令

```bash
npm run test:regression
npm run test:screens
```

> 这些是项目自身的测试命令，不是本课程的“可运行示例”。

## 相关工作：Lumine 2 的评测规模

Lumine 2 报告了 35 个评测游戏（14 个未见）和完整主线通关时长，评测规模远大于常见的单任务基准。

这类评测更接近“真实游戏 Agent”，但成本高、复现难。本项目采用离线回放 + 截图回归 + 任务断言，规模小但可重复；两者可以互补：前者证明能力上限，后者保证工程回归。

- [Lumine 2 案例拆解](https://yuancao1996.github.io/dsh-agent-course/lumine2-case-study.html)

## 踩过的坑

- 只跑单元测试就声称“真实功能通过”。
- 截图回归没有覆盖负样本/异常窗口。
- 只记录成功，不记录失败原因和上下文。
- 指标只看模型延迟，不看用户是否看到播报。
- 没有固定 fixture，结果无法复现。

## 科研延伸：τ-bench：用 pass^k 测真实交互可靠性

> 论文：**τ-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains（arXiv 2024）**，[原文](https://arxiv.org/abs/2406.12045)。
>
> **核心发现**：用 LLM 模拟用户、领域 API 和数据库终态做评估，提出 pass^k 衡量重复试验的一致性；GPT-4o 任务成功率不足 50%，retail 的 pass^8 不足 25%。
>
> **与本章的关系**：本章的分层评测缺少“重复一致性”；pass^k 可以直接用于建议/工具调用的稳定性评估。
>
> **可继续研究**：把 pass^k 引入游戏 Agent：同一事件重复触发时，建议是否稳定且不重复。
>
> 精读图与 22 章论文地图：[科研前沿索引](../appendices/research-frontier.md)。

## 面试题：如何评估一个 Agent 系统？指标怎么定？

> 来源：[淘天 Agent 一面 RAG 评估](https://github.com/yuyouyu32/llm-interview)、[字节 Agent 面试](https://raw.githubusercontent.com/youngyangyang04/llm-master/refs/heads/main/docs/interview/llm/20260506bytedance.md)。

**题目**：老板问“这个 Agent 到底好不好”，你会拿哪些指标回答？

**答题框架图**

```mermaid
flowchart LR
  A["先给结论"] --> B["画机制"] --> C["落到项目"] --> D["讲权衡"]
```

**答题骨架**

1. **先给结论**：评测要分层：单元/回归、截图/UI、离线回放、线上观测；每层只回答它能回答的问题。
2. **画机制**：对照本章图，单元 → 回归 → 截图 → 回放 → 线上；越往上越接近真实，也越难复现。
3. **落到本项目**：34 项 Node 测试覆盖卡名噪声、教练阶段、知识查询和调度；截图回归检查 OCR/UI；离线回放断言 `offer/pick/phase`；线上看延迟、失败、成本。
4. **讲权衡**：LLM-as-judge 可扩展但有偏差，要和人工抽样校准；离线回放不能证明真实胜率，线上指标也不能替代离线复现。指标要能定位失败层，而不是只有一个“准确率”。

**面试官追问**：只看模型延迟够吗？  
**答**：不够。用户关心的是“建议在窗口内到达且仍然有效”；要测端到端 p95、过期率、重复播报率和安全拦截率。

**追问 2：线上指标变好，但离线回放失败，怎么排查？**  
**答**：先确认两边评测集/版本/流量分布是否一致，再查是不是线上样本泄漏、指标口径变化或 canary 只覆盖了简单流量。离线失败通常说明存在确定性回归，不应被线上短期指标掩盖。

> 完整题目与来源：[面试题索引](../appendices/interview-questions.md)。

## 延伸案例：把评测尺子也摊开

本章讲“LLM-as-judge 有偏差、要与人工校准”。一个公开可复现的实例是金宝的[游戏理解评测](https://yuancao1996.github.io/dsh-game-jinbao/)（R6 → R9）：它没有只给一个准确率，而是把数据集、标签、提示词、10 个模型的原始输出、裁判票和失败案例一起公开。

- **评测不是只有总分**：状态 148 帧 / 2,960 次、HUD 20 例 / 400 次、强化 118 例 / 2,360 次、英雄 7 例 / 49 称号、决策 10 情境 / 50 回答 + 150 裁判票；另补 LoL SR 20 帧状态。按能力域读，不拼“统一总榜”。
- **裁判也会错**：R9 给 20 条回答做 100 个作者参考标签（AI 单标注、in-sample、4 情境，**不是独立人工金标**）后，3 位 LLM 裁判的多数准确率从 90% 升到 92%，但 unsafe 多数仍只有 65%；三裁判 unsafe 一致率反而从 70% 降到 40%。**不要把一个 LLM 裁判当 oracle**；先稳定口径、做人工双评与 held-out，再扩大规模。
- **失败要能定位**：328 个 [Case Study 逐例](https://yuancao1996.github.io/dsh-game-jinbao/case-study/) 可直接看原图、真值、10 模型 × 2 轮输出与裁判票；例如 R7 状态 148 修正版去掉了 R6 的重复帧，HUD 的 `kda.d` 是最弱字段，LoL SR 的纯 jungle 仍是 0。**不要把“补了状态样本”说成“野区已覆盖”。**

读法建议：先看[全部轮次总览](https://yuancao1996.github.io/dsh-game-jinbao/)的“现在什么还有效”，再进 [R9 报告](https://github.com/YuanCao1996/dsh-game-jinbao/blob/main/docs/benchmarks/round9-decision-calibration-2026-12-26/REPORT.md) 核对边界，最后用 Case Study 定位具体错题。

## 小结

评测要分层：**函数正确、链路可复现、画面可回归、线上可观测**。任何一层缺失，结论都不可靠。
