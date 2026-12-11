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

## 小结

Action DSL 的价值是**缩小动作空间、可校验、可审计**；这是从建议走向操作的前提。
