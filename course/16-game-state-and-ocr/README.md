# 16 游戏状态与 OCR

## 本章要回答什么

- 游戏 Agent 的数据从哪里来，哪个来源更权威？
- LCU、Live API、截图/OCR 各负责什么？
- OCR 的完整流水线是什么，如何校验？
- 多源冲突时以谁为准？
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

### 一条状态融合 trace

| 阶段 | 发生什么 | 检查 |
|---|---|---|
| 1. 采集 | LCU 阶段、Live `allgamedata`、窗口截图 | 是否同一 match、是否当前帧 |
| 2. 结构化 | 解析字段、归一名称 | 缺字段是否显式 unknown |
| 3. OCR | 检测卡位/标题/标签并识别 | 是否有置信度 |
| 4. 候选 | OCR 结果进入 `offered`，不直接进 `owned` | 是否多读一致 |
| 5. 交叉验证 | 与 LCU/Live/玩家确认对比 | 冲突如何裁决 |
| 6. 写入状态 | 带来源、时间、置信度、matchId | 过期/旧局不能写入 |
| 7. 供 Agent | 裁剪成 facts 进入上下文 | 证据链可追溯 |

### 状态字段与来源

| 字段 | 来源 | 权威性 |
|---|---|---|
| 阶段/对局 session | LCU | 高 |
| 英雄/装备/血量 | Live API | 高（有字段时） |
| 敌方阵容 | Live `allPlayers` | 中（可能只有本人） |
| 强化候选/已拥有 | 截图 + OCR + 确认 | 中→高（需确认） |
| 玩家偏好 | 用户记忆/设置 | 中（仅作线索） |

每条状态都尽量带 `source`、`updated_at`、`confidence`；没有来源的字段不要伪装成事实。

### OCR pipeline

```text
找窗口 → 前台/尺寸校验 → 截图/PrintWindow → 预处理
→ 卡位/文本检测 → 识别 → 名称归一 → 多读投票
→ 候选/确认 → 写入状态
```

任何一步失败都要能降级/标记未知，而不是返回一个看似完整的错误结果。

### OCR 校验矩阵

| 风险 | 检查 | 处理 |
|---|---|---|
| 窗口不在前台 | 前台标题/进程 | 中止或重试 |
| 分辨率/DPI 变化 | 窗口尺寸/缩放 | 重新定位卡位 |
| 动画/hover 干扰 | 稳定帧/多帧一致 | 冻结帧或跳过 |
| 形近字/残字 | 词表 + 编辑距离 | 归一或 unknown |
| 低置信度 | 阈值 | 不写入 owned |
| 多源冲突 | LCU/Live/OCR 对比 | 以权威源为准并记录 |

### 多源冲突规则

1. 结构化且权威的 LCU/Live 优先；
2. OCR 只作为观察/候选；
3. 玩家显式确认可提升置信度；
4. 无法裁决时标记 `unknown`，不猜；
5. 冲突要记录证据链，便于回放定位。

### 失败模式与指标

常见失败：截到桌面、分辨率偏移、`allPlayers` 只有本人、OCR 把标签当卡名、动画干扰、旧帧写入。指标包括 OCR 准确率/unknown 率、识别延迟、状态新鲜度、截图回退率、冲突率、错误写入率。

### 什么时候不要 OCR

有结构化 API 时优先 API；OCR 适合补 API 缺失的面板/候选/聊天信息。不要用 OCR 去替代稳定接口，也不要在无法保证前台/分辨率时强行识别。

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

**追问 2：多源数据冲突时以谁为准？**  
**答**：结构化且权威的 LCU/Live 优先，OCR 只作观察/候选，玩家确认可提升置信度；无法裁决就标 `unknown`，并记录冲突证据，不能为了“看起来完整”而猜。

> 完整题目与来源：[面试题索引](../appendices/interview-questions.md)。

## 小结

游戏状态要**多源交叉验证**；OCR 是观察，不是事实本身。
