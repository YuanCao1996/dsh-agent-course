# 01 Agent 是什么

## 本章要回答什么

- Agent 和“更长的提示词”有什么区别？
- 观察、决策、行动、反馈如何形成闭环？
- Tool、Context、Memory 分别是什么？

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
