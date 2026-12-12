# 01 Agent 是什么

## 本章要回答什么

- Agent 和“更长的提示词”有什么区别？
- 观察、决策、行动、反馈如何形成闭环？
- 一个具体回合里，状态、上下文、记忆和终止条件如何衔接？
- Tool、Context、Memory 分别是什么？
- 什么任务不该用 Agent？

## 概念与问题

一个 Agent 的核心不是模型大小，而是循环：

```mermaid
flowchart LR
  O[Observation] --> D[Decision]
  D --> A[Action]
  A --> O2[New Observation]
  O2 --> D
```

![Agent 的最小闭环](../../assets/media/diagrams/chapters/01-what-is-agent.gif)

*图：Agent 的闭环不是一次问答；工具、上下文、记忆各有边界，终止条件让循环停下来。*

三个容易混淆的概念：

| 概念 | 是什么 | 不是什么 |
|---|---|---|
| Tool | 可调用的外部能力 | 不是模型自己编的结果 |
| Context | 本轮送给模型的全部信息 | 不是永久记忆 |
| Memory | 跨轮持久化的信息 | 不是自动等于上下文 |

Agent 必须有**终止条件**：信息足够、步数上限、不可恢复错误、人工停止。

### 一条具体的对局 trace

下面是一条**示意 trace**，时间数字只用于说明节奏，模块名来自本项目。它展示的是“闭环在工程里到底长什么样”，不是某一场真实对局的精确回放。

| 时间 | 环节 | 实际发生什么 |
|---|---|---|
| T+0.0s | 观察 | `collector.mjs` 读取 LCU 阶段、Live 实时数据和游戏截图；截图识别出三张强化卡 |
| T+0.1s | 状态更新 | `game-memory.js` 写入 `augment_offer` 事件；`offered` 记为 3 张，`owned` 不变 |
| T+0.2s | 决策 | `lol-coaching-plan.js` 选择 `postAugment` 阶段；检查触发条件、去重和有效性 |
| T+0.8s | 行动 | `cloud-agent.mjs` / `local-agent.mjs` 返回“选哪张、为什么”；建议写入广播/悬浮窗，**不执行键鼠** |
| T+1.0s | 反馈 | `overlay-state.mjs` 标记已展示；下一帧/事件继续进入，建议窗口内无新证据则保持静默 |
| T+9.0s | 终止 | 建议已展示且没有新证据，标记过期；下一次触发必须来自新的状态变化 |

这条 trace 里，闭环的每一段都有显式模块，**不是一条长 prompt 把观察、记忆、决策、输出全串起来**。所谓“Agent 工程”，很大一部分工作就是把这条链路做成可观察、可去重、可过期的。

### 最小 Agent 的七个部件

| 部件 | 在本项目中的对应 | 一句话 |
|---|---|---|
| Policy / Model | `cloud-agent.mjs` / `local-agent.mjs` | 根据当前上下文决定下一步 |
| Observation | `collector.mjs` | 环境返回的日志、截图、工具结果 |
| State | `game-memory.js` | 系统对当前局势的内部表示 |
| Context | `lol-coaching-plan.js` + `facts` | 本轮真正送给模型的那一小部分信息 |
| Action | 广播 / `overlay-state.mjs` | 对环境做的操作；本项目目前只是建议 |
| Feedback | 新事件、下一帧、玩家操作 | 行动后的新观察，闭环的关键 |
| Termination / Budget | `auto-coach.mjs` 的调度与有效性检查 | 什么时候继续、什么时候停 |

三个词再强调一次：

- **State** 是系统“记住的当前局势”，可以包含未送给模型的字段；
- **Context** 是本轮实际送进模型窗口的子集，有 token 预算；
- **Memory** 是跨轮持久化的信息，必须经过读取和裁剪才能进入 Context。

把一次任务里的 Observation → Action 序列记下来，就是 **trajectory（轨迹）**。后续做回放、评测和失败归因，主要靠它（第 18 章）。

### 什么时候不该用 Agent

Agent 不是默认答案。先问三个问题：

```mermaid
flowchart TD
  Q1["步骤固定且可验证？"] -->|是| W["Workflow / 规则"]
  Q1 -->|否| Q2["需要边做边看、动态选工具？"]
  Q2 -->|否| W
  Q2 -->|是| Q3["动作高风险或不可逆？"]
  Q3 -->|是| H["Agent + 人工审批 / 沙箱"]
  Q3 -->|否| A["Agent"]
```

- 固定、可拆、可验证的任务，优先用 Workflow；
- 没有反馈或没有评估方式的任务，Agent 也闭不了环；
- 延迟预算小于模型延迟时，应该走规则、缓存或快速路径；
- 高风险动作需要审批、沙箱或只读降级，不能只靠 prompt 约束。

选型细节见第 20 章；安全边界见第 12、19 章。

## 参考文献

- [ReAct: Synergizing Reasoning and Acting in Language Models](https://arxiv.org/abs/2210.03629)（2022-10）
- [Generative Agents: Interactive Simulacra of Human Behavior](https://arxiv.org/abs/2304.03442)（2023-04）
- [Agent AI: Surveying the Horizons of Multimodal Interaction](https://arxiv.org/abs/2401.03568)（2024-01）

## 高赞开源项目

| 项目 | Star | 可借鉴点 |
|---|---:|---|
| [ysymyth/ReAct](https://github.com/ysymyth/ReAct) | 约 4.3k | Thought → Action → Observation 循环 |
| [joonspk-research/generative_agents](https://github.com/joonspk-research/generative_agents) | 约 22k | 记忆流、反思、计划 |
| [MineDojo/Voyager](https://github.com/MineDojo/Voyager) | 约 7.3k | LLM 规划 + 技能库 + 自动课程 |
| [microsoft/ai-agents-for-beginners](https://github.com/microsoft/ai-agents-for-beginners) | 约 82k | 课程化讲解 Agent 构件 |

## 本项目怎么做

本项目的 Agent 循环不是“聊天框 + 一个 prompt”，而是由多个显式模块组成：

```mermaid
flowchart TB
  C[collector.mjs] --> M[game-memory.js]
  M --> P[lol-coaching-plan.js]
  P --> A[cloud-agent.mjs / local-agent.mjs]
  A --> X[auto-coach.mjs]
  X --> O[overlay-state.mjs]
```

### 观察

`collector.mjs` 同时读取：

- LCU 客户端接口（游戏阶段、选人、session）
- Live Client API（对局实时数据）
- 游戏窗口截图（OCR / 卡牌识别）

### 决策

`lol-coaching-plan.js` 根据阶段、事件、阵容和已选强化组装提示词；`auto-coach.mjs` 决定何时请求模型、何时静默。

### 行动

模型输出被写入广播/悬浮窗，而不是直接变成鼠标动作。当前产品的“行动”仍是**建议**，真实操作被限制在仿真 fixture 内。

### 代码片段

阶段计划不是写死的字符串，而是结构化 facts + 任务：

```js
const facts = {
  stage,
  me,
  allies,
  enemies,
  ownedAugments,
  recentEvents,
}
```

### 记忆

`game-memory.js` 保存对局快照、事件、装备变化、播报历史；它是“跨轮记忆”的主要承载者，而不是把全部历史反复塞进 prompt。

## 踩过的坑

- 把**候选强化**当成**已拥有强化**：模型会据此推荐错误出装。修复点是区分 `offered` 与 `owned`。
- 同英雄重名时，把队友的强化算到自己头上；需要按玩家身份而不是英雄名归属。
- `context` 越长越好是错觉：Prompt 有预算上限，超限会被网关拒绝。
- 没有终止条件时，Agent 会在同一状态反复请求模型，产生重复播报。

## 失败模式与终止条件

上面四条是项目里实际踩过的坑。放大到通用 Agent，常见失败可以归成六类：

| 失败模式 | 现象 | 工程处理 |
|---|---|---|
| 假观察 | 把候选、OCR 猜测或模型推断当成事实 | 证据分级、`unknown` 显式标记、多源交叉 |
| 工具错误传播 | 工具报错或返回空，模型继续编 | 错误回填、重试/降级、必要时中止 |
| 无进展循环 | 同一状态反复请求模型 | 状态哈希、动作去重、步数/时间上限 |
| 上下文漂移 | 越聊越偏，忘了当前任务 | 阶段任务、证据裁剪、重新锚定目标 |
| 越权动作 | 模型尝试高风险或不可逆操作 | 白名单、人工审批、沙箱、只读默认 |
| 重复播报 | 同一个事件反复说 | 事件去重、建议有效期、静默策略 |

终止不是一个 `if done` 字符串，而是一组可观察状态：

```mermaid
flowchart LR
  R["running"] --> S["success"]
  R --> B["budget_exceeded"]
  R --> N["no_progress"]
  R --> E["error"]
  R --> H["human_stop"]
```

- **success**：成功标准必须可观察，不能只信模型说“完成了”；
- **budget_exceeded**：步数、时间、token 任一超限；
- **no_progress**：状态哈希/关键字段连续多轮不变；
- **error**：工具或模型不可恢复错误，进入降级；
- **human_stop**：任何时刻都保留人工停止按钮。

`auto-coach.mjs` 里对应的就是触发、去重、有效性和背压；评测时要把这些终止原因一起统计（第 11 章），而不是只看“最后有没有输出”。

## 科研延伸：ReAct：推理与行动交替

> 论文：**ReAct: Synergizing Reasoning and Acting in Language Models（ICLR 2023）**，[原文](https://arxiv.org/abs/2210.03629)。
>
> **核心发现**：让模型交替生成推理轨迹和动作，再把环境观察回填；在知识密集与决策任务上优于只推理或只行动。
>
> **与本章的关系**：本章的闭环图就是 ReAct 的工程化版本：观察、决策、行动、反馈，外加工具/记忆边界和终止条件。
>
> **可继续研究**：研究“何时值得多想一步”：在实时约束下，推理深度与动作及时性如何权衡。
>
> 精读图与 22 章论文地图：[科研前沿索引](../appendices/research-frontier.md)。

## 面试题：Agent 和普通 Chatbot 的本质区别是什么？

> 来源：[字节 Agent 四面面经](https://raw.githubusercontent.com/youngyangyang04/llm-master/refs/heads/main/docs/interview/llm/20260506bytedance.md)、[阿里云 Agent 65 题](https://developer.aliyun.com/article/1739618)。

**题目**：都在调用大模型，为什么有的叫 Agent，有的只能叫 Chatbot？

**答题框架图**

```mermaid
flowchart LR
  A["先给结论"] --> B["画机制"] --> C["落到项目"] --> D["讲权衡"]
```

**答题骨架**

1. **先给结论**：Chatbot 是“单次、无状态”的输入输出；Agent 是“目标驱动 + 工具 + 记忆 + 循环反馈”的闭环执行体。
2. **画机制**：对照本章图，观察 → 决策 → 行动 → 反馈；中间要有 Context、Tool、Memory 三个边界，以及终止条件。
3. **落到本项目**：金宝同样是闭环，但“行动”被限制为写广播/悬浮窗建议；真实操作不执行，fixture 内才允许动作。没有终止条件时，模型会在同一状态反复请求，产生重复播报。
4. **讲权衡**：Agent 的自主性越强，越需要预算、步数上限、人工确认和可观测性；固定流程能解决的任务，不应该强行上 Agent。

**面试官追问**：Agent 的组成部分？  
**答**：规划、记忆、工具使用是经典三件套；工程上还要补终止条件、状态管理和安全边界。只背“Planning/Memory/Tool”不够，要能落回本章图的反馈边。

> 完整题目与来源：[面试题索引](../appendices/interview-questions.md)。

## 小结

Agent 的关键是**闭环 + 明确的工具/记忆边界 + 可验证的终止条件**，而不是把一切塞进 prompt。
