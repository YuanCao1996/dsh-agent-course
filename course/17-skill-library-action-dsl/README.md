# 17 技能库与 Action DSL

## 本章要回答什么

- 为什么不让模型直接输出鼠标坐标？
- 技能库应该怎么设计？
- Action DSL 如何校验、回滚和审计？

## 概念与问题

```mermaid
flowchart LR
  P[Planner] --> D[Action DSL]
  D --> V[Validator]
  V --> E[Executor]
  E --> O[Observation]
  O --> P
```

| 设计 | 问题 |
|---|---|
| 自由文本坐标 | 不可校验、易误点 |
| 自由 shell | 权限过大 |
| 技能名 + 参数 | 可校验、可审计 |
| 技能组合 | 表达力强但需编排 |

![Action DSL：把随便点缩成可校验的动作](../../assets/media/diagrams/chapters/17-skill-library-action-dsl.gif)

*图：自由坐标与结构化 Action DSL 的对比；白名单、范围、状态和频率校验后，动作才进入 fixture。*

## 参考文献

- [Voyager](https://arxiv.org/abs/2305.16291)（2023-05）
- [Cradle](https://arxiv.org/abs/2403.03186)（2024-03）
- [Code as Policies](https://arxiv.org/abs/2209.07753)（2022-09）

## 高赞开源项目

| 项目 | Star | 可借鉴点 |
|---|---:|---|
| [MineDojo/Voyager](https://github.com/MineDojo/Voyager) | 约 7.3k | 技能库、技能复用、自动课程 |
| [BAAI-Agents/Cradle](https://github.com/BAAI-Agents/Cradle) | 约 2.6k | 感知-规划-执行-反思 |
| [google-research/google-research](https://github.com/google-research/google-research) | 约 40k | Code as Policies 子目录 |

## 本项目怎么做

金宝当前**不执行真实游戏动作**，只做建议。仿真环境里的操作也仅针对 fixture。

### Action DSL 建议

```json
{
  "type": "buy",
  "item": "三相之力"
}
```

```json
{
  "type": "move",
  "target": {"x": 1200, "y": 700},
  "durationMs": 800
}
```

校验层应检查：

- 动作是否在白名单
- 目标是否在窗口/地图范围
- 当前状态是否允许
- 频率/预算是否超限

## 相关工作：Lumine 2 的动作协议

Lumine 2 把动作定义成 200ms 窗口：

```text
dx dy wheel + 6 个 33ms 按键 chunk
```

动作是定长、结构化的，非法动作不会部分执行。这比“模型输出一个鼠标坐标”更适合实时游戏，也更容易校验。

本项目当前只做建议；如果未来在 fixture 里扩展 Action DSL，可以借鉴“时间窗口 + 分块 + 校验”的设计，而不是自由文本坐标。

- [Lumine 2 案例拆解](https://yuancao1996.github.io/dsh-agent-course/lumine2-case-study.html)

## 踩过的坑

- 坐标没有做分辨率/窗口缩放。
- 技能参数没有类型校验。
- 动作执行失败没有回滚/重试策略。
- 只记录动作，不记录执行结果。
- 把真实客户端当 fixture 测试，越过安全边界。

## 科研延伸：Voyager：技能库与自动课程

> 论文：**Voyager: An Open-Ended Embodied Agent with Large Language Models（TMLR 2024）**，[原文](https://arxiv.org/abs/2305.16291)。
>
> **核心发现**：在 Minecraft 中用自动课程、技能库和迭代提示进行开放世界探索；技能以可执行代码保存，可组合复用。
>
> **与本章的关系**：本章的 Action DSL 是“技能库”的受限版本；Voyager 说明技能复用和课程设计能支撑长程任务。
>
> **可继续研究**：研究技能的有效性验证：技能执行失败/环境变化后，如何标记过期并重新生成。
>
> 精读图与 22 章论文地图：[科研前沿索引](../appendices/research-frontier.md)。

## 面试题：为什么不让模型直接输出鼠标坐标？如何约束动作空间？

> 来源：[工具调用面试指南](https://github.com/bcefghj/ai-agent-interview-guide)、[阿里云 Agent 65 题](https://developer.aliyun.com/article/1739618)。

**题目**：让模型直接“点这里”看起来最灵活，工程上为什么通常反对？

**答题框架图**

```mermaid
flowchart LR
  A["先给结论"] --> B["画机制"] --> C["落到项目"] --> D["讲权衡"]
```

**答题骨架**

1. **先给结论**：自由坐标不可校验、不可审计、易误操作；应把动作缩成结构化 Action DSL，执行前做白名单、范围、状态、频率校验。
2. **画机制**：对照本章图，自由坐标 vs 结构化动作；技能名+参数+前置条件，经过校验后才进入 fixture 执行。
3. **落到本项目**：金宝当前只做建议，不执行真实操作；未来若要扩展，动作只允许在 fixture 中执行，必须带 schema、白名单、范围/状态校验、失败记录和人工确认。
4. **讲权衡**：DSL 缩小了动作空间，表达力下降；技能组合可以提高表达力，但需要编排、回滚和审计。Lumine 2 的 200ms 结构化动作窗口也说明：定长、可校验比自由文本坐标更适合实时游戏。

**面试官追问**：动作执行失败怎么办？  
**答**：记录失败原因和上下文，按幂等/重试/回滚策略处理；高风险动作先 dry-run 或人工确认，不能静默重试。

> 完整题目与来源：[面试题索引](../appendices/interview-questions.md)。

## 小结

Action DSL 的价值是**缩小动作空间、可校验、可审计**；这是从建议走向操作的前提。
