# 01 Agent 是什么

## 本章目标

- 用一句话解释 Agent
- 理解「观察 → 思考 → 行动 → 观察」循环
- 知道 Tool、Context、Memory 的区别

## 前置要求

完成 [00 环境与学习地图](../00-setup/README.md)。

## 概念

一个 Agent 不是“更长的提示词”，而是一个循环：

```text
观察 Observation
  ↓
思考 Decision
  ↓
行动 Action
  ↓
观察结果 Observation
  ↓
继续或停止
```

### 三个关键区别

| 概念 | 是什么 | 不是什么 |
|---|---|---|
| Tool | Agent 可调用的外部能力 | 不是模型自己编出来的结果 |
| Context | 本轮送给模型的全部信息 | 不是永久记忆 |
| Memory | 跨轮保存的信息 | 不是自动等于上下文 |

### 什么时候停止

Agent 必须有终止条件：

- 得到足够信息
- 达到最大步数
- 工具返回不可恢复错误
- 人工要求停止

## 可运行示例

```bash
node examples/hello-agent/index.mjs
```

示例实现了一个确定性的 Agent 循环：

- 目标：计算 2 + 3
- 计划：调用 `add`
- 工具返回：`{"result":5}`
- 最终回答：5

它不调用大模型，目的是让你看清循环本身。

## 动手练习

在 `examples/hello-agent/index.mjs` 中：

1. 新增一个 `multiply` 工具；
2. 把目标改成「计算 2 + 3，再乘以 4」；
3. 观察 Agent 是否需要两轮工具调用。

## 自测

- [ ] 我能画出 Agent 循环
- [ ] 我能解释 Tool 和 Memory 的区别
- [ ] 我知道 Agent 为什么需要终止条件

## 下一步

[02 DSH 与插件模型](../02-dsh-and-plugins/README.md)
