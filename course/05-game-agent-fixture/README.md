# 05 游戏 Agent fixture

> 安全边界：本章只讨论 **fixture + 假 LCU/Live API**，不连接真实客户端。

## 本章要回答什么

- 游戏 Agent 的观察、决策、执行闭环是什么？
- 为什么要先做仿真，而不是直接接真实客户端？
- 仿真到底验证什么、不验证什么？
- 一条回放从录制到报告经过哪些步骤？
- 如何防止仿真误连真实客户端？

## 概念与问题

真实 LoL 对局不可重复、变化快，自动操作还有账号和合规风险。  
更安全的路线是：

```mermaid
flowchart LR
  R[真实录像] --> F[假 LCU/Live]
  F --> W[可控游戏窗口 fixture]
  W --> P[真实产品逻辑]
  P --> E[离线评测]
```

## 参考文献

- [Voyager](https://arxiv.org/abs/2305.16291)（2023-05）
- [Cradle](https://arxiv.org/abs/2403.03186)（2024-03）
- [JARVIS-1](https://arxiv.org/abs/2311.05997)（2023-11）
- [LOLPlay](https://export.arxiv.org/pdf/2611.03685)（2026-11）
- [MineDojo](https://arxiv.org/abs/2206.08853)（2022-06）

## 高赞开源项目

| 项目 | Star | 可借鉴点 |
|---|---:|---|
| [MineDojo/Voyager](https://github.com/MineDojo/Voyager) | 约 7.3k | 技能库、自动课程、记忆 |
| [BAAI-Agents/Cradle](https://github.com/BAAI-Agents/Cradle) | 约 2.6k | 截图-键鼠-反思闭环 |
| [CraftJarvis/JARVIS-1](https://github.com/CraftJarvis/JARVIS-1) | 约 417 | 多模态记忆、开放世界任务 |
| [answers111/LOLPlay](https://github.com/answers111/LOLPlay) | 约 15 | LoL 任务定义、成功判定、评测 |
| [MineDojo/MineDojo](https://github.com/MineDojo/MineDojo) | 约 2,286 | 开放世界 Agent 评测 |

## 本项目怎么做

### 数据采集

`tools/lol-companion/collector.mjs` 采集：

- LCU 游戏阶段 / 选人 / 对局 session
- Live Client API 对局数据
- 游戏窗口截图（OCR/卡牌识别）

### 对局记忆

`tools/dsh-coach-server/lib/game-memory.js` 将采集结果保存为快照，供 Agent 使用：

```text
state / events / items / augments / broadcasts
```

### 阶段任务

`tools/dsh-coach-server/lib/lol-coaching-plan.js` 根据阶段生成任务：

- opening
- purchase
- death
- postAugment
- coordination
- enemyChange

### 输出

`tools/dsh-onboarding/overlay-state.mjs` 把 Agent 结果投影成悬浮窗视图，包括：

- 推荐装备
- 强化排名
- 教练播报
- 阵容/胜率信息

### 仿真环境（开发用）

本项目配套的仿真环境在仓库外（`.tmp/jinbao-sim`）：

```text
record-match.mjs     录制真实对局
fake-client.mjs      假 LCU + 假 Live
fixture.exe          可控游戏窗口
run-sim.mjs          假客户端 + fixture + 真实 collector
run-full.mjs         假客户端 + fixture + 真实 main/overlay
```

这些工具只做本地开发调试，不进产品包，也不操作真实客户端。

![游戏 Agent 仿真：录制、假 API 与 fixture](../../assets/media/diagrams/chapters/05-game-agent-fixture.gif)

*图：录制、假 LCU/Live、fixture 与 collector 的隔离回路；真实客户端在运行时拒绝启动仿真。*

### 一条回放 trace

| 阶段 | 发生什么 | 产物/检查 |
|---|---|---|
| 1. 录制 | `record-match.mjs` 记录 LCU/Live 时间线与截图 | `timeline.jsonl`、时间戳、事件类型 |
| 2. 启动隔离 | 检查真实客户端不存在；启动假 LCU/Live 和 fixture | 端口 2999 可用、无真实进程 |
| 3. 回放 | 假客户端按时间线推进状态 | 事件顺序、时钟、重复次数 |
| 4. 跑真实逻辑 | 真实 `collector` / `main` / overlay 消费假数据 | 断言 `offer/pick/phase`、截图 |
| 5. 报告 | 生成通过/失败、截图差异、耗时 | 可复现报告，不是一句“看起来正常” |

**关键是“真实产品逻辑不改”**：只替换数据源和窗口，不替换被测的 collector/plan/overlay。

### 仿真测试矩阵

| 层级 | 固定什么 | 能证明什么 | 不能证明什么 |
|---|---|---|---|
| 单元测试 | 输入/输出 | 纯函数、解析、归一化 | 真实时序、UI |
| 契约测试 | 假 API 响应 | 接口字段、错误处理 | 模型质量 |
| 回放测试 | 时间线 + 假客户端 | 采集、阶段、去重、建议生成 | 真实对局胜率 |
| UI/截图回归 | 固定窗口/帧 | 悬浮窗渲染、OCR 区域 | 真实分辨率/性能 |
| 真机小流量 | 真实客户端 | 真实环境适配 | 可重复性、安全性 |

越往下越接近真实，但越难复现；不要用上层结果冒充下层结论。

### 仿真安全门

启动前至少检查：

- **真实客户端不在运行**；否则假 Live 的 2999 端口会冲突，也可能误读真实数据；
- **fixture 在前台**；否则截图/OCR 抓到的是桌面或其他窗口；
- **仿真工具不进产品包**；发布物里不能出现 `fake-client`、`fixture`、自动操作脚本；
- **不执行真实键鼠**；fixture 内的动作只影响受控窗口；
- **日志脱敏**；录制的玩家名、聊天、截图按隐私要求处理。

这五条不是“最佳实践”，是仿真不越界的底线。

### 可重复性的四个控制

| 控制 | 做法 | 目的 |
|---|---|---|
| 时钟 | 固定时间步/虚拟时钟，不用 `Date.now()` 直接驱动 | 同一时间线每次一致 |
| 随机 | 固定 seed；模型用固定回复或录制回放 | 排除随机波动 |
| 帧 | 按帧/事件推进，不按真实墙钟 | 可暂停、可单步 |
| 输入 | timeline 哈希 + fixture 版本 | 确认两次跑的是同一实验 |

### 常见失败模式

| 失败模式 | 现象 | 处理 |
|---|---|---|
| 回放缺玩家 | Live `allPlayers` 只有本人 | 录制时检查数据完整性 |
| 端口冲突 | 假 Live 启动失败 | 先检测/关闭真实客户端 |
| 窗口失焦 | OCR 抓到桌面 | 前台检查 + 失败重试/中止 |
| 动画干扰 | `card-watch` 读到 hover/选中态 | 冻结帧、高亮隔离、按稳定帧采样 |
| 时钟漂移 | 事件顺序对不上 | 虚拟时钟/时间线排序 |
| 旧 timeline | 代码已变，回放仍用旧数据 | 记录版本/哈希，升级后重录 |

### 仿真指标

- 回放确定性：同一 timeline 连续跑 N 次结果一致率；
- 断言通过率：`offer/pick/phase` 与预期一致的比例；
- OCR/识别稳定性：同一帧多次识别的一致率；
- flake rate：无代码改动却偶发失败的比例；
- 覆盖率：录到的阶段/事件类型是否覆盖主要分支；
- 回放耗时：一次全链路跑多久。

### sim2real gap

仿真通过不代表真实可用。典型差距：

- 真实客户端版本/字段变化；
- 分辨率、DPI、窗口模式变化；
- 真实网络延迟、模型延迟、并发；
- 玩家行为与录制分布不同；
- 反作弊/合规边界。

所以仿真报告要写清“验证了哪一层”，线上还要小流量验证。相关讨论见第 18 章。

## 相关工作：Lumine 2

Lumine 2（2026-11）展示了端到端“像素 → 键鼠”的通用游戏 Agent：720p/5Hz 观察、30Hz 动作、SASH 双时间尺度记忆，在完整 AAA 游戏上做长程评测。

它和本项目的选择相反：Lumine 2 直接操作真实游戏，而金宝只做建议，并把操作限制在 fixture。把它作为“能力上限与安全边界”的对照案例，而不是可照搬的实现。

- [Lumine 2 案例拆解](https://yuancao1996.github.io/dsh-agent-course/lumine2-case-study.html)
- 技术报告：https://arxiv.org/abs/2612.02332

## 踩过的坑

- 自定义/人机局的 Live `allPlayers` 可能只有本人，导致回放没有敌方数据。
- 假 Live 占用 2999，与真实对局冲突；仿真前必须关闭真实客户端。
- 游戏窗口必须保持前台，否则截图和 OCR 会抓到别的窗口。
- 录制画面里的原有 hover/选中动画会干扰 `card-watch`，需要冻结帧或高亮隔离。
- 悬浮窗脚本有语法/编码问题时，页面看起来“没效果”，实际是解析失败。
- 只做仿真不等于真实可用；仿真验证的是接口、时序和回归，不是真实对局胜率。

## 科研延伸：Cradle：统一截图到键鼠的通用控制

> 论文：**Cradle: Empowering Foundation Agents Towards General Computer Control（arXiv 2024）**，[原文](https://arxiv.org/abs/2403.03186)。
>
> **核心发现**：用截图作为统一输入、键鼠作为统一输出，通过六个模块完成规划、记忆、执行；在四款商业游戏和 OSWorld 上验证，并完成 RDR2 40 分钟任务。
>
> **与本章的关系**：本章 fixture 的目标就是可控地复现“截图→动作→反馈”；Cradle 说明统一接口的收益与代价。
>
> **可继续研究**：研究 sim2real 与可复现性：如何让仿真中的策略在真实游戏/软件上保持稳定。
>
> 精读图与 22 章论文地图：[科研前沿索引](../appendices/research-frontier.md)。

## 面试题：如何测试一个“不确定”的 Agent？

> 来源：[字节 Agent 面试](https://raw.githubusercontent.com/youngyangyang04/llm-master/refs/heads/main/docs/interview/llm/20260506bytedance.md)、[Harness 工程面试](https://leetcode.cn/discuss/post/4020674/harnessmian-shi-zhen-ti-jie-xi-by-chow-2-ck1b/)。

**题目**：模型输出不确定、游戏状态又一直在变，你怎么做可重复的测试？

**答题框架图**

```mermaid
flowchart LR
  A["先给结论"] --> B["画机制"] --> C["落到项目"] --> D["讲权衡"]
```

**答题骨架**

1. **先给结论**：把“模型不确定性”与“环境不确定性”分开。环境用 fixture + 假 API 固定，模型用 mock/固定回复或记录回放固定；能确定的部分写断言，不能确定的部分做统计评估。
2. **画机制**：对照本章图，录制 → 假 LCU/Live → fixture → collector；真实客户端存在时拒绝启动仿真。
3. **落到本项目**：`record-match.mjs` 录制时间线，`fake-client.mjs` 回放 LCU/Live，`fixture.exe` 显示受控窗口，真实 collector 跑闭环；输出 `offer/pick/phase` 断言和截图报告。
4. **讲权衡**：仿真能证明接口、时序、回归，不证明真实对局胜率；要明确“这一层测什么、不测什么”。

**面试官追问**：为什么不直接连真实客户端测？  
**答**：不可重复、有账号/合规风险，而且真实操作会越过安全边界；fixture 是工程选择，不是能力妥协。

**追问 2：回放通过就能说明线上有效吗？**  
**答**：不能。回放只证明固定输入下的接口、时序和回归；真实版本、分辨率、网络、玩家分布都可能不同。要写清仿真覆盖到哪一层，并保留线上小流量验证。

> 完整题目与来源：[面试题索引](../appendices/interview-questions.md)。

## 小结

游戏 Agent 的难点不是“让模型说一句建议”，而是**稳定的数据采集 + 可复现的仿真 + 可验证的动作/评测闭环**。
