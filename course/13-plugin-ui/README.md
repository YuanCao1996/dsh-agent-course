# 13 插件 UI

## 本章要回答什么

- DSH Client 插件如何注册 UI？
- Slot / 组件 / 生命周期是什么关系？
- 为什么“插件安装成功”不等于“UI 显示”？

## 概念与问题

```mermaid
flowchart TB
  B[Bundle] --> M[package.json dsh.client]
  M --> L[Client module loader]
  L --> S[Slots]
  S --> C[Component]
```

| 概念 | 作用 |
|---|---|
| Slot | 页面预留的扩展点 |
| Client module | 浏览器侧 JS 模块 |
| Component | React 组件 |
| inject | 声明依赖的 Client 服务 |

## 参考文献

- DSH 官方插件文档：`references/ui-plugin.md`
- DSH 模板：`templates/decoration/client.js`
- [microsoft/vscode-extension-samples](https://github.com/microsoft/vscode-extension-samples)（约 10k star）

## 高赞开源项目

| 项目 | Star | 可借鉴点 |
|---|---:|---|
| [microsoft/vscode-extension-samples](https://github.com/microsoft/vscode-extension-samples) | 约 10k | 扩展点/命令/视图组织 |
| [NanmiCoder/dsh-agent-teams](https://github.com/NanmiCoder/dsh-agent-teams) | 约 3.2k | DSH Client 插件工程结构 |
| [microsoft/autogen](https://github.com/microsoft/autogen) | 约 62k | 多 Agent UI/Studio 参考 |

## 本项目怎么做

金宝的悬浮窗是独立 WinForms 进程，不是 DSH Client 插件：

- `tools/desktop-release/strategy-overlay.ps1`
- `tools/desktop-release/overlay-ui.ps1`
- `tools/dsh-onboarding/overlay-state.mjs`

如果要做 DSH 插件 UI，应参考 DSH 的 `client.js` 模板，而不是照搬金宝悬浮窗。

### 代码片段（示意）

```js
ctx.slots.inject('conversation.composer.dock', () =>
  ctx.slots.register({ name: 'conversation.composer.dock', id: 'my-widget' }, Widget),
)
```

## 踩过的坑

- slot 名称在版本间变化，硬编码旧名称会静默失败。
- 插件安装成功但 Client 模块未加载，页面无变化。
- 缺少 locale/icon，插件列表显示异常。
- 客户端代码没有清理逻辑，热更新后重复注册。
- 没有在真实会话中验证，只看了安装日志。

## 小结

UI 插件要同时验证**安装、启用、Client 加载、slot 注册、实际渲染**五件事。
