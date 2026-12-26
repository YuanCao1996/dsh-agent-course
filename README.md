# DSH Agent Course

> 从 0 到 1 学习 **Agent 开发** 与 **DeepSeek Harness（DSH）插件**。  
> 面向：Agent 初学者、大学生、游戏玩家、DSH 插件开发者。

**英文版：** [English edition](translations/en/README.md)

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Chapters](https://img.shields.io/badge/chapters-22-blue)](course/README.md)
[![GitHub Pages](https://img.shields.io/badge/Pages-online-brightgreen)](https://yuancao1996.github.io/dsh-agent-course/)

> **在线阅读：** https://yuancao1996.github.io/dsh-agent-course/

[![课程导读](assets/media/course-intro.gif)](https://yuancao1996.github.io/dsh-agent-course/media.html)

> 24 秒视频/GIF 导读：[课程导读](https://yuancao1996.github.io/dsh-agent-course/media.html)

![DSH Agent Course 课程地图](assets/architecture/course-map.svg)

## 从这里开始

如果你是第一次来：

- **想先看全貌**：[课程地图](course/00-course-map/README.md) · [视频导读](https://yuancao1996.github.io/dsh-agent-course/media.html)
- **想写 DSH 插件**：[02 DSH 与插件模型](course/02-dsh-and-plugins/README.md) → [03 第一个 DSH 插件](course/03-first-dsh-plugin/README.md)
- **想做游戏 Agent**：[05 游戏 Agent fixture](course/05-game-agent-fixture/README.md) → [16 游戏状态与 OCR](course/16-game-state-and-ocr/README.md) → [19 Capstone](course/19-capstone-safe-operation/README.md)
- **想找引用/资料**：[参考文献索引](references/papers.md) · [高赞项目索引](references/projects.md)

## 先说明

这是一套**阅读型课程**，不是可运行网站或 Notebook：

- 页面只负责讲解、引用和展示代码片段；
- 每章都附 **参考文献、高赞开源项目、本项目实现、踩坑记录、代码/图示/表格**；
- 每章末尾附 **面试题与答题骨架**，把概念、项目证据和权衡连起来；索引见 [面试题索引](appendices/interview-questions.md)；
- 每章附 **科研延伸论文**，面向读研/读博读者；含核心发现、与项目的关系和可继续研究的问题，索引见 [科研前沿](appendices/research-frontier.md)。

学习方式是：

```text
读章节 → 看参考文献 → 对照本项目源码 → 记录问题 → 自己写代码
```

## 评测档案：金宝看得多准？

课程里的“评测”不是纸上谈兵：金宝把**游戏理解评测**的数据集、标签、提示词、模型原始输出与脚本都公开了。你可以直接看模型在真实游戏画面上**错在哪**，而不是只看一个总分。

- **最新 Round 9**：决策评审校准——20 条作者参考 / 100 标签；3 位 LLM 裁判基线 vs 校准（多数准确率 90%→92%，但 unsafe 多数仍只有 65%、一致率反而 70%→40%）；附 LoL SR 20 帧状态补充。
- **按能力域**：状态 148 帧（R7 修正版，已去重 R6 重复帧）· 强化 118 例 · HUD 20 例 · 英雄 7 例 / 49 称号 · 装备 5 例 · 决策 10 情境 + R9 校准 · LoL SR 20 帧。
- **328 个 Case Study 逐例**：原图、真值、10 模型 × 2 轮预测、裁判票，筛选与按难度排序都能点开看；[R7 状态 148 修正版逐图](https://yuancao1996.github.io/dsh-game-jinbao/case-study/#state) 已重建。
- **边界**：不是统一总分榜；R8 决策未人工校准；R9 作者参考是 AI 单标注、in-sample、4 情境，**不是独立人工金标**；LoL SR **纯 jungle 0**。

[🧭 全部轮次总览](https://yuancao1996.github.io/dsh-game-jinbao/) · [🧩 Case Study 案例库（328 逐例）](https://yuancao1996.github.io/dsh-game-jinbao/case-study/) · [🌐 R9 看板](https://yuancao1996.github.io/dsh-game-jinbao/benchmarks/round9-decision-calibration-2026-12-26/site/index.html) · [📄 R9 报告](https://github.com/YuanCao1996/dsh-game-jinbao/blob/main/docs/benchmarks/round9-decision-calibration-2026-12-26/REPORT.md)

## 课程目录

| 章节 | 内容 | 状态 |
|---|---|---|
| [00 课程地图与源码阅读方法](course/00-course-map/README.md) | 项目地图、源码阅读顺序 | ✅ |
| [01 Agent 是什么](course/01-what-is-agent/README.md) | 循环、Tool、Context、Memory | ✅ |
| [02 DSH 与插件模型](course/02-dsh-and-plugins/README.md) | Profile/Bundle/Patch/Host/Client | ✅ |
| [03 第一个 DSH 插件](course/03-first-dsh-plugin/README.md) | 包结构、入口、安装验证 | ✅ |
| [04 工具调用与 ReAct](course/04-tool-use-and-react/README.md) | Tool schema、Observation、终止 | ✅ |
| [05 游戏 Agent fixture](course/05-game-agent-fixture/README.md) | 假 LCU/Live、可控窗口、回放 | ✅ |
| [06 上下文工程](course/06-context-engineering/README.md) | 上下文取舍、预算、结构化事实 | ✅ |
| [07 记忆](course/07-memory/README.md) | 对局快照、跨局记忆、隔离 | ✅ |
| [08 规划与任务分解](course/08-planning/README.md) | 阶段、触发、去重、过期 | ✅ |
| [09 多 Agent 协作](course/09-multi-agent/README.md) | 分工、共享状态、成本 | ✅ |
| [10 RAG 与知识库](course/10-rag-and-knowledge/README.md) | 数据版本、检索、校验 | ✅ |
| [11 评测、回归与可观测性](course/11-evaluation-observability/README.md) | 单测/截图/回放/线上 | ✅ |
| [12 安全与人工审批](course/12-safety-and-human-approval/README.md) | 动作分级、白名单、审计 | ✅ |
| [13 插件 UI](course/13-plugin-ui/README.md) | slot、Client、渲染验证 | ✅ |
| [14 插件配置与生命周期](course/14-plugin-config-lifecycle/README.md) | Config、ctx.effect、热更新 | ✅ |
| [15 插件测试与发布](course/15-plugin-testing-release/README.md) | 打包、文件校验、发布 | ✅ |
| [16 游戏状态与 OCR](course/16-game-state-and-ocr/README.md) | LCU/Live/截图/OCR | ✅ |
| [17 技能库与 Action DSL](course/17-skill-library-action-dsl/README.md) | 动作空间、校验、审计 | ✅ |
| [18 离线回放与评测](course/18-offline-replay-evaluation/README.md) | fixture/假 API/报告 | ✅ |
| [19 Capstone：从建议到安全操作](course/19-capstone-safe-operation/README.md) | 分级、里程碑、安全边界 | ✅ |
| [20 Agent 设计模式](course/20-agent-design-patterns/README.md) | 工作流、路由、编排、评估器 | ✅ |
| [21 MCP 与工具协议](course/21-mcp-and-tool-protocols/README.md) | MCP、JSON-RPC、工具契约、权限 | ✅ |

附录与索引：[参考文献](references/papers.md) · [高赞项目](references/projects.md) · [DSH 兼容矩阵](appendices/dsh-compatibility.md) · [Prompt Injection 与数据安全](appendices/prompt-injection-security.md) · [Lumine 2 案例](appendices/lumine2-case-study.md) · [DSH 源码审计](appendices/dsh-source-audit.md)。

## 本项目

“本项目”指金宝开源游戏 Agent：

**https://github.com/YuanCao1996/dsh-game-jinbao**

它是独立桌面应用，不是 DSH 插件包；DSH 相关包主要作为运行时/依赖使用。课程会明确区分 DSH 通用插件机制与金宝自己的 Agent/数据/悬浮窗实现。

### 项目数据流

![金宝 Agent 与仿真数据流](assets/architecture/project-dataflow.svg)

### LoL 海克斯大乱斗：5 杀实战与悬浮窗

下面截取自金宝官网 LoL 演示视频：本局 KDA 为 **5/3/15**。第一张是双杀瞬间，第二张是三张海克斯卡识别与右侧悬浮窗。

![LoL 海斗实战：双杀瞬间，本局 5 杀](assets/screenshots/real-match-replay.jpg)

![三张海克斯卡与右侧悬浮窗](assets/screenshots/real-match-overlay.jpg)

## 参考与灵感

- [microsoft/ai-agents-for-beginners](https://github.com/microsoft/ai-agents-for-beginners)
- [microsoft/generative-ai-for-beginners](https://github.com/microsoft/generative-ai-for-beginners)
- [NirDiamant/GenAI_Agents](https://github.com/NirDiamant/GenAI_Agents)
- [humanlayer/12-factor-agents](https://github.com/humanlayer/12-factor-agents)
- [NanmiCoder/dsh-agent-teams](https://github.com/NanmiCoder/dsh-agent-teams)

## 如果这门课帮到你

如果这套课程帮你少踩一个坑，欢迎 **Star**；也欢迎提 Issue 告诉我你希望补哪一章。

- [GitHub 仓库](https://github.com/YuanCao1996/dsh-agent-course)
- [v1.0.0 Release](https://github.com/YuanCao1996/dsh-agent-course/releases/tag/v1.0.0)
- [在线课程](https://yuancao1996.github.io/dsh-agent-course/)

## 索引、引用与机器可读入口

- [sitemap.xml](https://yuancao1996.github.io/dsh-agent-course/sitemap.xml)：全部中英文页面
- [robots.txt](https://yuancao1996.github.io/dsh-agent-course/robots.txt)：允许搜索引擎与 AI 爬虫
- [llms.txt](https://yuancao1996.github.io/dsh-agent-course/llms.txt)：给 AI Agent 的课程索引
- [llms-full.txt](https://yuancao1996.github.io/dsh-agent-course/llms-full.txt)：章节机器清单
- [CITATION.cff](https://github.com/YuanCao1996/dsh-agent-course/blob/main/CITATION.cff)：论文/教学引用信息

## 贡献与许可

见 [CONTRIBUTING.md](CONTRIBUTING.md)。MIT License。
