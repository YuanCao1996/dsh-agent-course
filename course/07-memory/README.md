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

## 小结

记忆的价值在于**可检索、可过期、可隔离**；不是把更多文本永久保存。
