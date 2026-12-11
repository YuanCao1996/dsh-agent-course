# 14 插件配置与生命周期

## 本章要回答什么

- DSH 插件如何声明和校验配置？
- `apply` 中注册的资源如何清理？
- 配置更新、热更新、重启分别何时生效？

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

## 小结

配置和生命周期的关键是**声明式 schema、可清理资源、明确生效条件**。
