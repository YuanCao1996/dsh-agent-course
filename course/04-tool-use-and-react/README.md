# 04 工具调用与 ReAct

## 本章目标

- 理解 Tool 的输入输出契约
- 理解 ReAct 的循环和终止条件
- 能写出带工具调用的最小 Agent

## 前置要求

- 完成 01
- 会基础 JavaScript

## Tool 是什么

Tool 不是“让模型随便写代码”，而是：

```text
name: add
description: 计算两个数字之和
input:  { "a": number, "b": number }
output: { "result": number }
```

模型负责选择工具和填参数，宿主负责真正执行。

## ReAct 循环

```text
Thought: 我需要先算 2 + 3
Action: add({"a":2,"b":3})
Observation: {"result":5}
Thought: 已经得到结果
Answer: 5
```

## 一个重要的工程原则

不要让模型直接输出任意鼠标坐标或 shell 命令。

优先让模型输出：

- 技能名
- 结构化参数
- 可校验的 Action DSL

再由宿主执行。

## 练习

1. 给 hello-agent 加一个 `lookupScore` 工具；
2. 让 Agent 先查分数，再判断是否大于 60；
3. 加最大步数 3，防止循环。

## 自测

- [ ] 我能写 Tool 的 schema
- [ ] 我知道 Observation 必须回填给模型
- [ ] 我知道为什么需要最大步数

## 下一步

[05 游戏 Agent fixture](../05-game-agent-fixture/README.md)
