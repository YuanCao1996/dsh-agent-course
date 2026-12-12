# 00 课程地图与源码阅读方法

## 本章要回答什么

- 这门课怎么读，为什么不做“可运行示例”
- 本项目由哪些模块组成
- 怎么对照源码读 Agent 课程

## 概念与问题

这是阅读型课程，页面不能执行代码。课程的目标不是“点一下跑起来”，而是建立可迁移的理解：

```text
概念 → 参考文献 → 开源实现 → 本项目实现 → 踩坑 → 自己动手写
```

每章都按固定结构写：

- 本章要回答什么
- 概念与图示
- 参考文献
- 高赞开源项目
- 本项目怎么做
- 踩过的坑
- 代码片段与表格

![课程地图：阅读路径与每章固定结构](../../assets/media/diagrams/chapters/00-course-map.gif)

*图：课程主线从概念、宿主、证据、仿真到验收；每章的固定结构保证内容可对照、可复查。*

## 参考文献

- [Agent AI: Surveying the Horizons of Multimodal Interaction](https://arxiv.org/abs/2401.03568)（2024-01）
- [A Survey on LLM-based Autonomous Agents](https://arxiv.org/abs/2308.11432)（2023-08）
- [The Rise and Potential of Large Language Model Based Agents](https://arxiv.org/abs/2309.07864)（2023-09）
- [microsoft/ai-agents-for-beginners](https://github.com/microsoft/ai-agents-for-beginners)（约 82k star）

## 高赞开源项目

| 项目 | Star | 可借鉴点 |
|---|---:|---|
| [microsoft/generative-ai-for-beginners](https://github.com/microsoft/generative-ai-for-beginners) | 约 125k | 编号课程、每章固定结构、翻译目录 |
| [microsoft/ai-agents-for-beginners](https://github.com/microsoft/ai-agents-for-beginners) | 约 82k | Agent 课程主线：工具、规划、多 Agent、生产化 |
| [NirDiamant/GenAI_Agents](https://github.com/NirDiamant/GenAI_Agents) | 约 25k | 章节索引表、示例目录组织 |
| [humanlayer/12-factor-agents](https://github.com/humanlayer/12-factor-agents) | 约 28k | 把工程原则单独成篇 |

## 本项目怎么做

本项目是独立桌面应用：

**https://github.com/YuanCao1996/dsh-game-jinbao**

它不是 DSH 插件包，但依赖 DSH 的运行时/工具包，并在自己的进程里组织 Agent、游戏数据、悬浮窗和发布。

关键目录：

| 路径 | 作用 |
|---|---|
| `tools/cloud-desktop/main.mjs` | 桌面主进程入口，启动 collector、coach、overlay、server |
| `tools/cloud-desktop/auto-coach.mjs` | 自动教练调度与播报发布 |
| `tools/cloud-desktop/cloud-agent.mjs` | 云端 Agent 上下文构建 |
| `tools/cloud-desktop/local-agent.mjs` | 本地模型 Agent |
| `tools/lol-companion/collector.mjs` | LCU / Live 数据采集 |
| `tools/dsh-coach-server/lib/game-memory.js` | 对局记忆与上下文快照 |
| `tools/dsh-coach-server/lib/lol-coaching-plan.js` | 阶段任务与提示词 |
| `tools/dsh-onboarding/overlay-state.mjs` | 悬浮窗状态投影 |
| `tools/dsh-coach-server/lib/index.js` | 教练工具与 HTTP/SSE 服务 |

### 源码阅读顺序

```text
main.mjs
  → collector.mjs
  → game-memory.js
  → lol-coaching-plan.js
  → cloud-agent.mjs / local-agent.mjs
  → auto-coach.mjs
  → overlay-state.mjs
```

### 代码片段

`main.mjs` 的入口是显式的模块装配，而不是一个巨型 Agent 文件：

```js
import { createCloudCoach } from './auto-coach.mjs'
import { createCloudAgent } from './cloud-agent.mjs'
import { createGameMemory } from '../dsh-coach-server/lib/game-memory.js'
```

> 片段来自公开仓库，仅用于说明模块边界，不要求在当前页面运行。

## 踩过的坑

- 把**产品发布包**和**课程示例**混在同一个仓库，发布 tag / release 会干扰课程。
- 用“能跑”作为唯一标准，结果页面没有执行环境时，读者无法验证。
- 只列概念、不标源码路径，读者看完仍不知道真实项目长什么样。
- 不标 Star 和发布日期，读者无法判断资料的新旧与热度。

## 科研延伸：游戏 Agent 的研究地图

> 论文：**A Survey on Large Language Model-Based Game Agents（arXiv 2024）**，[原文](https://arxiv.org/abs/2404.02039)。
>
> **核心发现**：综述把游戏 Agent 拆成环境、观察/动作、记忆、规划与评测，并指出统一环境与可复现基准仍然稀缺。
>
> **与本章的关系**：课程地图正好对应它的分层：概念 → 宿主 → 证据 → 仿真 → 验收；研究选题可以从“缺少统一评测”切入。
>
> **可继续研究**：设计一个跨游戏/跨模式的评测协议，同时记录成功率、子目标、延迟和失败类型。
>
> 精读图与 22 章论文地图：[科研前沿索引](../appendices/research-frontier.md)。

## 面试题：如何在 3 分钟内讲清一个 Agent 项目？

> 来源：[字节番茄小说 Agent 一面](https://raw.githubusercontent.com/youngyangyang04/llm-master/refs/heads/main/docs/interview/llm/bytedance_fanqie_agent_intern_interview.md)：面试官会连续追问“为什么这样做 → 怎么实现 → 怎么证明有效”。

**题目**：你做过一个 Agent 项目，请用 3 分钟讲清楚它解决了什么问题、怎么做的、效果如何。

**答题框架图**

```mermaid
flowchart LR
  A["先给结论"] --> B["画机制"] --> C["落到项目"] --> D["讲权衡"]
```

**答题骨架**

1. **先给结论**：一句话说清“谁在什么场景下，遇到什么约束，系统替他完成了什么”。
2. **画机制**：只画主链路，不堆名词。对照本章图：概念 → 宿主 → 证据 → 仿真 → 验收。
3. **落到本项目**：金宝是本地优先的游戏教练：`collector` 采集 LCU/Live/截图 → `game-memory` 保存对局事实 → 阶段任务组装上下文 → Agent 生成建议 → 悬浮窗展示；真实客户端只读，操作只发生在 fixture。
4. **讲权衡与失败**：实时窗口与模型延迟冲突，所以有 fast/deep/drop 调度；推荐只基于当前证据，过期就作废；最后要能说出“哪些指标证明有效、哪些结论我不敢下”。

**面试官追问**：这个项目最难的地方？  
**答**：不是让模型说一句建议，而是让证据新鲜、建议可过期、失败可复现。对照本章图，把“数据流”和“验收链路”分开讲，比背架构名更有说服力。

> 完整题目与来源：[面试题索引](../appendices/interview-questions.md)。

## 小结

课程的目标是让你能**读懂一个真实 Agent 项目**，并知道下一步该查什么论文、看哪个开源项目、对照哪段源码。
