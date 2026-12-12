# 07 记忆

## 本章要回答什么

- Context、Memory、日志三者有什么区别？
- 对局记忆应该保存什么？
- 跨对局记忆为什么更容易出隐私和污染问题？

## 概念与问题

```mermaid
flowchart TB
  L[Raw logs] --> S[Snapshot]
  S --> C[Current context]
  S --> M[Memory store]
  M --> C
```

| 层 | 生命周期 | 本项目的例子 |
|---|---|---|
| 原始日志 | 整局/长期 | `logs/lol-live-*.jsonl` |
| 对局快照 | 当前对局 | `game-memory.js` |
| 当前上下文 | 单次请求 | `cloud-agent.mjs` |
| 跨局记忆 | 多局 | 用户记忆/偏好（需明确授权） |

## 参考文献

- [MemGPT: Towards LLMs as Operating Systems](https://arxiv.org/abs/2310.08560)（2023-10）
- [Generative Agents](https://arxiv.org/abs/2304.03442)（2023-04）
- [Voyager](https://arxiv.org/abs/2305.16291)（2023-05）

## 高赞开源项目

| 项目 | Star | 可借鉴点 |
|---|---:|---|
| [joonspk-research/generative_agents](https://github.com/joonspk-research/generative_agents) | 约 22k | 记忆流、反思、计划 |
| [MineDojo/Voyager](https://github.com/MineDojo/Voyager) | 约 7.3k | 技能记忆与跨任务复用 |
| [CraftJarvis/JARVIS-1](https://github.com/CraftJarvis/JARVIS-1) | 约 417 | 多模态记忆增强 |
| [letta-ai/letta](https://github.com/letta-ai/letta) | 约 20k | 分层记忆系统实践 |

## 本项目怎么做

`tools/dsh-coach-server/lib/game-memory.js` 负责：

- 保存对局快照
- 读取最近事实
- 提供事件窗口
- 为云 Agent 提供 `currentFacts`

`tools/dsh-onboarding/overlay-state.mjs` 负责把状态投影成悬浮窗视图；它不是模型记忆，而是显示层状态。

![记忆分层：日志、快照、上下文与跨局偏好](../../assets/media/diagrams/chapters/07-memory.gif)

*图：日志、快照、上下文、跨局偏好的分层；按 matchId/TTL 读取，并做隐私隔离。*

### 代码片段

```js
async currentFacts(game, match) {
  const [current, saved] = await Promise.all([load(game, match), preferences(game)])
  return { current, preferences: saved.slice(-6) }
}
```

## 相关工作：Lumine 2 的推理片段记忆

Lumine 2 除了最近帧，还保存 reasoning episode，并在后续步骤回填。这比“只存对局快照”更接近人类的长程记忆：既记状态，也记“当时为什么这样决策”。

金宝的 `game-memory.js` 目前以对局快照和事件窗口为主，可以借鉴“阶段决策摘要”这一层，但要先解决过期、去重和隐私问题。

- [Lumine 2 案例拆解](https://yuancao1996.github.io/dsh-agent-course/lumine2-case-study.html)

## 踩过的坑

- 把日志当记忆：每次重新解析，慢且容易读到旧局。
- 对局结束后仍用旧快照：需要 matchId 和结束状态校验。
- 跨局记忆污染：上一局的英雄/强化被带到下一局。
- 记忆里存隐私数据：玩家名、聊天、账号信息要脱敏。
- 只写不读：记忆没有检索入口，等于没有。

## 科研延伸：A-MEM：会组织、链接和演化的记忆

> 论文：**A-MEM: Agentic Memory for LLM Agents（NeurIPS 2025）**，[原文](https://arxiv.org/abs/2502.12110)。
>
> **核心发现**：借鉴 Zettelkasten：新记忆写成带上下文/关键词/标签的 note，与历史记忆建立链接，并触发旧记忆的属性更新；在六个基础模型上报告提升。
>
> **与本章的关系**：本章的记忆分层偏工程快照；A-MEM 提供“记忆网络”的研究视角，尤其是链接和演化。
>
> **可继续研究**：研究记忆污染与纠错：错误记忆如何被检测、回滚和隔离。
>
> 精读图与 22 章论文地图：[科研前沿索引](../appendices/research-frontier.md)。

## 面试题：Agent 的 Memory 怎么设计？长期记忆如何防止污染？

> 来源：[字节 Agent 四面面经](https://raw.githubusercontent.com/youngyangyang04/llm-master/refs/heads/main/docs/interview/llm/20260506bytedance.md)、[阿里云 Agent 65 题](https://developer.aliyun.com/article/1739618)。

**题目**：工作记忆、短期记忆、长期记忆分别放什么？记忆冲突和过期怎么处理？

**答题框架图**

```mermaid
flowchart LR
  A["先给结论"] --> B["画机制"] --> C["落到项目"] --> D["讲权衡"]
```

**答题骨架**

1. **先给结论**：按生命周期分层：工作记忆放当前步骤状态，短期记忆放本轮会话，长期记忆放跨会话偏好/经验；关键事实以当前外部数据为准。
2. **画机制**：对照本章图，日志 → 快照 → 本轮上下文 → 跨局偏好；按 `matchId`/TTL 读取，并做隐私隔离。
3. **落到本项目**：`game-memory` 保存对局快照、事件、装备/强化变化、播报历史；`currentFacts` 给云 Agent 提供本轮事实；跨局偏好只作线索，不能当成本局已拥有。
4. **讲权衡**：长期记忆写入要过滤（用户确认/工具验证），读取要按用户/对局硬过滤；冲突时用时间戳/置信度/显式确认，不能简单覆盖。

**面试官追问**：记忆越多越好吗？  
**答**：不是。冗余会抬高检索延迟、干扰召回；要做语义去重、摘要、分层和过期，且每条记忆可追溯来源。

> 完整题目与来源：[面试题索引](../appendices/interview-questions.md)。

## 小结

记忆的价值在于**可检索、可过期、可隔离**；不是把更多文本永久保存。
