# 07 记忆

## 本章要回答什么

- Context、Memory、日志三者有什么区别？
- 对局记忆应该保存什么，按什么结构保存？
- 记忆如何写入、检索、更新和遗忘？
- 冲突记忆怎么裁决，跨局记忆如何避免污染？
- 跨对局记忆为什么更容易出隐私问题？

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

### 记忆的类型

| 类型 | 存什么 | 本项目的例子 |
|---|---|---|
| Working memory | 当前步骤的临时状态 | 当前阶段、待处理触发 |
| Episodic memory | 具体发生过什么 | 某一局的关键事件、播报历史 |
| Semantic memory | 稳定事实/偏好 | 英雄偏好、常用出装 |
| Procedural memory | 怎么做某件事 | 阶段策略、技能/工具用法 |

工程上不必照搬心理学分类，但要有明确的**生命周期和读取入口**，否则“记忆”只是日志。

### 一条记忆生命周期 trace

| 阶段 | 发生什么 | 检查 |
|---|---|---|
| 1. 事件 | 对局里发生击杀/出装/强化选择 | 是否属于当前 match |
| 2. 抽取 | 从日志/截图提取结构化记忆项 | 是否事实，不是模型推断 |
| 3. 写入 | 写入来源、时间、作用域、置信度、TTL | 是否有权限、是否脱敏 |
| 4. 检索 | 按用户/对局/语义/时间过滤 | 是否只读当前作用域 |
| 5. 排序 | recency + relevance + importance + confidence | 冲突项是否被标记 |
| 6. 注入 | 裁剪后进入本轮 Context | 是否带来源、是否过期 |
| 7. 遗忘 | TTL/用户删除/对局结束清理 | 是否真的删掉，而不是只隐藏 |

### 记忆项的最小 schema

示意字段（不是完整实现）：

```text
id, type, scope, source, created_at, updated_at,
confidence, ttl, version, content, evidence_ref
```

关键不是字段多，而是**每条记忆都能回答：从哪来、属于谁、什么时候、有多可信、什么时候过期**。

### 冲突裁决与遗忘

| 情况 | 裁决策略 |
|---|---|
| 新旧冲突 | 以新版本/新时间戳为准，旧项标记 `superseded` |
| 来源冲突 | 外部实时数据 > 用户确认 > 工具验证 > 模型推断 |
| 置信度冲突 | 高置信度优先；差距小则标记 `unknown` |
| 作用域冲突 | 当前对局 > 跨局偏好；跨局只作线索 |
| 用户要求删除 | 硬删除或不可恢复化，并记录删除审计 |
| TTL 到期 | 读时过滤 + 定期清理，不能只靠“不再读” |

### 记忆检索排序

不要只做向量 top-k。常见打分：

- **recency**：越新越相关，但旧偏好可能仍然有效；
- **relevance**：与当前 query/阶段的语义相关度；
- **importance**：是否关键事件/用户明确偏好；
- **confidence**：来源是否可靠；
- **scope**：是否属于当前用户/对局。

排序后还要做去重、冲突标记和预算裁剪，再进入 Context。

### 隐私与授权

- 跨局记忆必须**明确授权**，默认不写；
- 最小化：不存聊天正文、玩家名、账号信息；
- 可删除：用户能查看、导出、删除；
- 可隔离：不同用户/账号/对局不能串；
- 可审计：谁在什么时候写入/读取了哪条记忆。

### 失败模式

| 失败模式 | 现象 | 处理 |
|---|---|---|
| 把日志当记忆 | 每次重解析，慢且读到旧局 | 快照 + matchId 校验 |
| 记忆污染 | 上一局英雄/强化带到下一局 | 作用域硬过滤 + 版本 |
| 错误归属 | 队友强化算到玩家头上 | 按玩家身份，不按英雄名 |
| 只写不读 | 存了很多，决策没用上 | 明确检索入口 + 命中率 |
| 无限增长 | 存储和检索越来越慢 | TTL、摘要、归档 |
| 隐私泄漏 | 记忆里出现聊天/账号 | 脱敏、授权、删除 |

### 记忆指标

- 检索命中率：需要记忆时是否取到；
- 污染率：错误记忆进入 Context 的比例；
- 冲突率：同一事实多版本的比例；
- 过期率：读到 TTL 外记忆的比例；
- 存储/检索延迟；
- 删除完成率与审计覆盖率。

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

**追问 2：用户要求删除记忆，系统怎么保证真的删了？**  
**答**：删除要覆盖主存储、检索索引、缓存/摘要和备份策略；删除后不可恢复化或进入受控审计；再做一次检索验证，确认不会通过旧摘要或向量索引被召回。

> 完整题目与来源：[面试题索引](../appendices/interview-questions.md)。

## 小结

记忆的价值在于**可检索、可过期、可隔离**；不是把更多文本永久保存。
