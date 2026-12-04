# DSH Agent Course

> 从 0 到 1 学习 **Agent 开发** 与 **DeepSeek Harness（DSH）插件**。  
> 面向：Agent 初学者、大学生、游戏玩家、DSH 插件开发者。

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## 这门课解决什么问题

- 看了很多 Agent 概念，但没跑通过一个 Agent；
- 会调 API，但不知道工具、记忆、规划怎么串；
- 想给 DSH 写插件，不知道从 package、patch、entry 开始；
- 是游戏玩家，想看懂游戏 Agent 怎么从“建议”走到“操作”。

课程按 **先跑 → 再懂 → 再改 → 再扩展** 组织。

## 适合谁

| 人群 | 路径 | 目标 |
|---|---|---|
| 游戏玩家 / 非开发者 | A | 运行、观察、看懂效果 |
| Agent 初学者 / 大学生 | B | 写出第一个 Agent 和工具调用 |
| DSH 插件开发者 | C | 做出可安装的 DSH 插件骨架 |
| 游戏 Agent 开发者 | D | 在 fixture 仿真中完成操作闭环 |

详见 [learning-paths.md](learning-paths.md)。

## 课程目录

| 章节 | 内容 | 时间 | 状态 |
|---|---|---|---|
| [00 环境与学习地图](course/00-setup/README.md) | 安装、克隆、跑通示例 | 20 分钟 | 完成 |
| [01 Agent 是什么](course/01-what-is-agent/README.md) | 观察-思考-行动循环 | 30 分钟 | 完成 |
| [02 DSH 与插件模型](course/02-dsh-and-plugins/README.md) | Profile、Bundle、Patch、Host/Client | 30 分钟 | 完成 |
| [03 第一个 DSH 插件](course/03-first-dsh-plugin/README.md) | 完整可安装插件示例与验证 | 45 分钟 | 完成 |
| [04 工具调用与 ReAct](course/04-tool-use-and-react/README.md) | Tool schema、Observation、终止条件 | 45 分钟 | 完成 |
| [05 游戏 Agent fixture](course/05-game-agent-fixture/README.md) | 假 LCU/Live、fixture、安全边界 | 60 分钟 | 骨架 |

后续计划：上下文工程、记忆、规划、多 Agent、评测、插件 UI、发布、游戏 Agent Capstone。  
路线图见 [course/README.md](course/README.md)。

## 5 分钟跑起来

```bash
git clone https://github.com/YuanCao1996/dsh-agent-course.git
cd dsh-agent-course
node examples/hello-agent/index.mjs
```

第一个示例不需要 API Key，用来理解“计划 → 工具 → 观察 → 回答”。

## 课程原则

1. 先跑再懂：每章都有可执行内容或验收标准。
2. 每章独立：不要求先读完全部前置。
3. 代码可验证：示例必须能运行，或明确标注 skeleton。
4. 安全边界：游戏 Agent 只使用 fixture + 假 API，不接真实客户端。
5. 面向真实项目：示例尽量来自金宝项目的真实架构。

## 参考与灵感

- [microsoft/ai-agents-for-beginners](https://github.com/microsoft/ai-agents-for-beginners)
- [microsoft/generative-ai-for-beginners](https://github.com/microsoft/generative-ai-for-beginners)
- [NirDiamant/GenAI_Agents](https://github.com/NirDiamant/GenAI_Agents)
- [humanlayer/12-factor-agents](https://github.com/humanlayer/12-factor-agents)
- [NanmiCoder/dsh-agent-teams](https://github.com/NanmiCoder/dsh-agent-teams)

## 贡献与许可

见 [CONTRIBUTING.md](CONTRIBUTING.md)。MIT License。
