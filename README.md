# DSH Agent Course

> 从 0 到 1 学习 **Agent 开发** 与 **DeepSeek Harness（DSH）插件**。  
> 面向：Agent 初学者、大学生、游戏玩家、DSH 插件开发者。

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## 先说明

这是一套**阅读型课程**，不是可运行网站或 Notebook：

- 页面只负责讲解、引用和展示代码片段；
- 不提供“点击运行”的示例；
- 每章都附 **参考文献、高赞开源项目、本项目实现、踩坑记录、代码/图示/表格**。

学习方式是：

```text
读章节 → 看参考文献 → 对照本项目源码 → 记录问题 → 自己写代码
```

## 适合谁

| 人群 | 建议路径 | 目标 |
|---|---|---|
| 游戏玩家 / 非开发者 | A | 看懂 Agent 与游戏 Agent 的整体结构 |
| Agent 初学者 / 大学生 | B | 建立 Agent 开发知识体系 |
| DSH 插件开发者 | C | 理解 DSH 插件模型并知道去哪里看真实实现 |
| 游戏 Agent 开发者 | D | 理解游戏数据、决策、执行与评测闭环 |

详见 [learning-paths.md](learning-paths.md)。

## 课程目录

| 章节 | 内容 | 状态 |
|---|---|---|
| [00 课程地图与源码阅读方法](course/00-course-map/README.md) | 课程结构、项目地图、如何读源码 | ✅ |
| [01 Agent 是什么](course/01-what-is-agent/README.md) | 观察-思考-行动、工具、上下文、记忆 | ✅ |
| [02 DSH 与插件模型](course/02-dsh-and-plugins/README.md) | Harness、Profile、Bundle、Patch、Host/Client | ✅ |
| [03 第一个 DSH 插件](course/03-first-dsh-plugin/README.md) | 插件包结构、入口、安装与验证 | ✅ |
| [04 工具调用与 ReAct](course/04-tool-use-and-react/README.md) | Tool schema、Observation、循环、终止 | ✅ |
| [05 游戏 Agent fixture](course/05-game-agent-fixture/README.md) | 假 LCU/Live、可控窗口、回放、评测 | ✅ |

后续计划：上下文工程、记忆、规划、多 Agent、RAG、评测、插件 UI、发布、游戏 Agent Capstone。  
路线图见 [course/README.md](course/README.md)。

## 本项目

课程中的“本项目”指金宝开源游戏 Agent：

**https://github.com/YuanCao1996/dsh-game-jinbao**

它是一个独立桌面应用，不是 DSH 插件包；DSH 相关包主要作为运行时/依赖使用。课程会明确区分：

- DSH 的通用插件机制；
- 金宝自己的 Agent、工具、数据与悬浮窗实现。

## 参考与灵感

- [microsoft/ai-agents-for-beginners](https://github.com/microsoft/ai-agents-for-beginners)
- [microsoft/generative-ai-for-beginners](https://github.com/microsoft/generative-ai-for-beginners)
- [NirDiamant/GenAI_Agents](https://github.com/NirDiamant/GenAI_Agents)
- [humanlayer/12-factor-agents](https://github.com/humanlayer/12-factor-agents)
- [NanmiCoder/dsh-agent-teams](https://github.com/NanmiCoder/dsh-agent-teams)

## 贡献与许可

见 [CONTRIBUTING.md](CONTRIBUTING.md)。MIT License。
