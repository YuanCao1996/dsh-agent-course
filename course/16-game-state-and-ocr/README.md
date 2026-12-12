# 16 游戏状态与 OCR

## 本章要回答什么

- 游戏 Agent 的数据从哪里来？
- LCU、Live API、截图/OCR 各负责什么？
- 为什么 OCR 结果不能直接当事实？

## 概念与问题

```mermaid
flowchart LR
  L[LCU] --> S[State]
  V[Live API] --> S
  W[Window capture] --> O[OCR]
  O --> S
  S --> A[Agent]
```

| 来源 | 优点 | 局限 |
|---|---|---|
| LCU | 结构化、权威 | 局内信息有限 |
| Live API | 实时数据 | 部分对局缺字段 |
| 截图/OCR | 能看到面板/聊天 | 受分辨率、前景、动画影响 |

![游戏状态与 OCR：多源交叉验证](../../assets/media/diagrams/chapters/16-game-state-and-ocr.gif)

*图：LCU/Live/截图三源汇合，OCR 结果先成为候选，经确认才写入 owned；未知不猜。*

## 参考文献

- [Riot Live Client Data API](https://developer.riotgames.com/docs/lol#game-client-api)（官方文档）
- [Tesseract OCR](https://github.com/tesseract-ocr/tesseract)（约 78k star）
- [PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR)（约 94k star）
- [LOLPlay](https://export.arxiv.org/pdf/2611.03685)（2026-11）

## 高赞开源项目

| 项目 | Star | 可借鉴点 |
|---|---:|---|
| [tesseract-ocr/tesseract](https://github.com/tesseract-ocr/tesseract) | 约 78k | OCR 基线 |
| [PaddlePaddle/PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR) | 约 94k | 中文 OCR/检测 |
| [answers111/LOLPlay](https://github.com/answers111/LOLPlay) | 约 15 | LoL 实时视觉任务与判定 |

## 本项目怎么做

`tools/lol-companion/collector.mjs`：

- 轮询 LCU 阶段/session
- 请求 Live `allgamedata`
- 调用 `capture-augments.ps1` / `card-watch.ps1`

`tools/lol-companion/capture-augments.ps1`：

- 找 `League of Legends` 窗口
- PrintWindow/屏幕回退
- OCR 标题/标签
- 输出 `augment_offer`

### 代码片段

```js
const all = await liveRequest('/liveclientdata/allgamedata')
const state = compactState(all)
```

## 踩过的坑

- 窗口不在前台，截到桌面。
- 分辨率不是 1920×1080，坐标/OCR 全偏。
- `allPlayers` 只有 activePlayer：回放无敌方数据。
- OCR 把标签/残字当卡名。
- 面板动画/原画面 hover 干扰选卡判定。

## 科研延伸：SeeAct：视觉规划不是瓶颈，grounding 才是

> 论文：**GPT-4V(ision) is a Generalist Web Agent, if Grounded（ICML 2024）**，[原文](https://arxiv.org/abs/2401.01614)。
>
> **核心发现**：GPT-4V 在真实网站上做 Agent，若人工把文本计划 grounding 到元素，可完成 51.1% 任务；自动 grounding 仍是主要瓶颈，HTML+视觉结合最好。
>
> **与本章的关系**：本章的 OCR/卡位/词表归一就是游戏场景的 grounding；名字识别错，后面全错。
>
> **可继续研究**：研究游戏 HUD 的视觉 grounding：卡槽、图标、文本、动画干扰下的稳定定位。
>
> 精读图与 22 章论文地图：[科研前沿索引](../appendices/research-frontier.md)。

## 面试题：OCR/多模态结果如何融合与校验？

> 来源：[美团多模态 Agent 一面](https://github.com/yuyouyu32/llm-interview)、[字节 Agent 面试](https://raw.githubusercontent.com/youngyangyang04/llm-master/refs/heads/main/docs/interview/llm/20260506bytedance.md)。

**题目**：截图 OCR 识别出三个卡名，你敢直接当成玩家已拥有吗？

**答题框架图**

```mermaid
flowchart LR
  A["先给结论"] --> B["画机制"] --> C["落到项目"] --> D["讲权衡"]
```

**答题骨架**

1. **先给结论**：OCR 只是观察，不是事实。要把 LCU/Live 的结构化数据、截图候选、玩家确认分开，做多源交叉验证。
2. **画机制**：对照本章图，LCU/Live/截图 → 合并状态 → OCR+词表归一 → 候选 offer → 确认/未知；未收录或形近字要标记未知，不能猜。
3. **落到本项目**：`collector` 同时读 LCU 阶段、Live `allgamedata` 和截图；`capture-augments` 找窗口、PrintWindow/屏幕回退、OCR 标题；轮次变化或玩家确认后才写入 `ownedAugments`。
4. **讲权衡**：全屏视觉模型泛化好但慢、贵、定位不稳；固定卡位+词表快且可解释，但布局一变就要维护。窗口必须前台，否则截到桌面。

**面试官追问**：怎么降低 OCR 误判？  
**答**：卡位约束、词表/形近字归一、同一槽位多读一致才采纳、冲突置空、必要时让玩家确认；同时记录证据链，便于回放定位。

> 完整题目与来源：[面试题索引](../appendices/interview-questions.md)。

## 小结

游戏状态要**多源交叉验证**；OCR 是观察，不是事实本身。
