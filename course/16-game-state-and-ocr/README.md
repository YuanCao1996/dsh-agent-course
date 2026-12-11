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

## 小结

游戏状态要**多源交叉验证**；OCR 是观察，不是事实本身。
