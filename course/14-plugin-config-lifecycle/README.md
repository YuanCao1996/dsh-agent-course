# 14 插件配置与生命周期

## 本章要回答什么

- DSH 插件如何声明和校验配置？
- `apply` 中注册的资源如何清理，顺序是什么？
- 配置更新、热更新、重启分别何时生效？
- 如何观测插件生命周期，定位“旧代码还在跑”？

## 概念与问题

```mermaid
flowchart LR
  M[Manifest] --> P[Patch config]
  P --> A[apply ctx config]
  A --> E[ctx.effect / ctx.on]
  E --> D[Dispose]
```

| 机制 | 用途 |
|---|---|
| `Config` | 插件配置 schema 校验 |
| `ctx.effect` | 注册资源并返回清理函数 |
| `ctx.on` | 监听事件 |
| HMR | 热更新，不等于所有改动立即生效 |
| Restart | 替换已安装包/新 JS 模块时通常需要 |

![配置与生命周期：Fiber 状态与 effect 清理](../../assets/media/diagrams/chapters/14-plugin-config-lifecycle.gif)

*图：Fiber 状态链与 effect 逆序清理；配置校验失败进入 FAILED，HMR 不等于所有改动能立即生效。*

### 一条配置变更 trace

| 阶段 | 发生什么 | 检查 |
|---|---|---|
| 1. 读取配置 | 加载插件配置 | 是否完整、是否来自正确 profile |
| 2. Schema 校验 | 同步校验类型/必填/范围 | 失败 → FAILED，不激活 |
| 3. 应用 | `apply(ctx, config)` 注册工具/监听/资源 | 是否使用新配置 |
| 4. 旧资源处理 | 先 dispose 旧 effect，再注册新 effect | 逆序、await、幂等 |
| 5. live 验证 | 调用一次能力/触发一次事件 | 行为是否真的改变 |
| 6. 观测 | 记录配置版本、Fiber 状态、effect 数量 | 能否定位旧代码 |

### 配置 schema 与校验

- 配置是**声明式 schema**，不是“运行时随便传对象”；
- 校验在启动前同步执行，失败会抛 `ValidationError`；
- 异步校验不支持，需要异步初始化放到 `apply` 里；
- 配置是**整体替换**，不是深合并；缺省字段要显式给默认值；
- 配置里不要放密钥/token，敏感信息走安全存储。

### HMR 还是 restart

| 变更类型 | HMR 可能生效 | 通常需要 restart |
|---|---|---|
| 配置值 | 视实现 | 已安装包替换 |
| Host 逻辑 | 部分 | 新入口/新依赖 |
| Client 模块 | 部分 | 模块缓存/新静态资源 |
| slot/API 版本 | 不一定 | 是 |

判断标准不是“开发时能不能热更”，而是**运行时是否真的加载了新代码**：新会话、诊断、版本号、一次 smoke test。

### effect 清理规则

- 每个 `ctx.effect` 返回 disposer；
- disposer 按注册**逆序**执行；
- 支持异步清理，但要 `await`；
- 清理要幂等，重复调用不报错；
- 不要在 disposer 里依赖已经销毁的上下文；
- 定时器、监听器、订阅、子进程都要有对应清理。

### 生命周期状态

`PENDING → LOADING → ACTIVE → UNLOADING → DISPOSED`，失败进入 `FAILED`。状态不是装饰：它决定“现在能不能调用能力”“旧资源是否已释放”。

### 失败模式

| 失败模式 | 现象 | 处理 |
|---|---|---|
| Schema 校验失败 | 插件不 ACTIVE，日志不显眼 | 主动查插件行/诊断 |
| 配置深合并误判 | 旧字段残留 | 整体替换 + 默认值 |
| 旧 effect 未清理 | timer/监听器重复 | 逆序 dispose + await |
| HMR 假生效 | 改了代码行为没变 | 新会话/restart 验证 |
| 权限过宽 | 配置/密钥泄漏 | 最小权限 + 安全存储 |

### 生命周期指标

- 配置校验失败率；
- Fiber 状态分布（ACTIVE/FAILED/UNLOADING）；
- effect 注册/清理数量差；
- 新会话激活率；
- 配置版本与运行版本一致率；
- 启动/清理耗时。

## 参考文献

- DSH 官方文档：`references/configuration.md`、`references/host-plugin.md`
- [cordiverse/cordis](https://github.com/cordiverse/cordis)（约 10k star）
- [NanmiCoder/dsh-agent-teams](https://github.com/NanmiCoder/dsh-agent-teams)（约 3.2k star）

## 高赞开源项目

| 项目 | Star | 可借鉴点 |
|---|---:|---|
| [cordiverse/cordis](https://github.com/cordiverse/cordis) | 约 10k | 插件上下文与生命周期 |
| [NanmiCoder/dsh-agent-teams](https://github.com/NanmiCoder/dsh-agent-teams) | 约 3.2k | 真实 DSH 插件配置/兼容性文件 |
| [microsoft/vscode-extension-samples](https://github.com/microsoft/vscode-extension-samples) | 约 10k | 配置与激活/停用生命周期 |

## 本项目怎么做

金宝不是 DSH 插件，但有自己的配置与生命周期：

- `settings.json`、`overlay-display.json`、`speech-settings.json`
- `main.mjs` 启动/关闭 collector、overlay、server
- `cleanup-state.ps1` 等脚本负责清理仿真进程

### 代码片段

```js
ctx.effect(() => {
  const timer = setInterval(tick, 1000)
  return () => clearInterval(timer)
})
```

## 源码对照

> 审计版本：DSH Desktop Runtime `0.2.2-rc.5`，Cordis `4.1.0`。

- `Config` 校验发生在插件启动前；校验失败会抛 `ValidationError`，不是静默忽略；
- 异步 schema 校验会被拒绝；
- `ctx.effect` 返回的 disposer 按注册**逆序**执行，支持异步清理；
- Fiber 状态至少包括 `PENDING`、`LOADING`、`ACTIVE`、`FAILED`、`UNLOADING`、`DISPOSED`；
- 这些状态说明“安装成功”只是开始，激活/清理仍要验证。

## 踩过的坑

- 配置覆盖是**整体替换**，不是深合并。
- 热更新后旧资源没清理，注册重复。
- 配置校验失败时插件不激活，但日志不明显。
- 重启时机判断错误，以为已生效其实还是旧代码。
- 配置文件权限过宽，泄露 token。

## 科研延伸：AgentOps：生命周期可观测性

> 论文：**AgentOps: Enabling Observability of LLM Agents（arXiv 2024）**，[原文](https://arxiv.org/abs/2411.05285)。
>
> **核心发现**：系统梳理 Agent 全生命周期应追踪的 artifact 和数据，提出 AgentOps 的分类，用于监控、日志和异常检测。
>
> **与本章的关系**：本章的配置/状态/清理/热更新，本质上是生命周期治理；没有 trace，就很难定位“旧代码还在跑”。
>
> **可继续研究**：研究插件生命周期的 trace schema：配置版本、Fiber 状态、effect 清理和 live 状态如何关联。
>
> 精读图与 22 章论文地图：[科研前沿索引](../appendices/research-frontier.md)。

## 面试题：插件配置、热更新和资源清理怎么设计？

> 来源：[Harness 工程面试真题](https://leetcode.cn/discuss/post/4020674/harnessmian-shi-zhen-ti-jie-xi-by-chow-2-ck1b/)、[DSH 源码审计](../appendices/dsh-source-audit.md)。

**题目**：配置改了但插件行为没变，或者热更新后旧资源还占着，怎么排查和设计？

**答题框架图**

```mermaid
flowchart LR
  A["先给结论"] --> B["画机制"] --> C["落到项目"] --> D["讲权衡"]
```

**答题骨架**

1. **先给结论**：配置是启动前同步校验，资源必须可清理；HMR 不等于所有改动立即生效，替换已安装包通常需要 restart。
2. **画机制**：对照本章图，Config → Fiber 状态（PENDING/LOADING/ACTIVE/FAILED/UNLOADING/DISPOSED）→ `apply` 注册 effect → 逆序 dispose。
3. **落到本项目**：金宝有自己的 `settings.json`、overlay 显示配置和 cleanup 脚本；启动/关闭 collector、overlay、server 要有明确生命周期，避免残留进程。
4. **讲权衡**：配置整体替换而非深合并；异步配置校验不支持；清理可异步但要按逆序 await，避免旧 timer/监听器泄漏。

**面试官追问**：配置校验失败会怎样？  
**答**：插件不进入 ACTIVE，通常进入 FAILED；日志未必显眼，所以要主动验证插件行和诊断信息。

**追问 2：热更新后旧 timer 还在跑，怎么查？**  
**答**：先确认旧 Fiber 是否 UNLOADING/DISPOSED、`ctx.effect` 的 disposer 是否按逆序执行且被 await；再查定时器/监听器是否在 cleanup 中释放。用 effect 数量差、重复日志或新会话对比来确认。

> 完整题目与来源：[面试题索引](../appendices/interview-questions.md)。

## 小结

配置和生命周期的关键是**声明式 schema、可清理资源、明确生效条件**。
