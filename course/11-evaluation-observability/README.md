# 11 评测、回归与可观测性

## 本章要回答什么

- Agent 的效果怎么量化？
- 单元测试、真实截图回归、离线回放分别测什么？
- 出问题时如何定位是数据、模型还是 UI？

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

> 完整题目与来源：[面试题索引](../appendices/interview-questions.md)。

## 小结

评测要分层：**函数正确、链路可复现、画面可回归、线上可观测**。任何一层缺失，结论都不可靠。
