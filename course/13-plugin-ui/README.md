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

![插件 UI：五道门都过了才算显示](../../assets/media/diagrams/chapters/13-plugin-ui.gif)

*图：安装、启用、Client 加载、slot 注册、渲染五道门；任何一道失败都可能表现为“页面没变化”。*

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

## 源码对照

> 审计版本：DSH Desktop Runtime `0.2.2-rc.5`。

| 字段 | 源码含义 |
|---|---|
| `dsh.client.platform` | 必填 string |
| `dsh.client.inject` | 客户端包名依赖，**不是** Cordis 服务注入 |
| `dsh.client.immediately` | 第一阶段预取标记 |
| `dsh.client.external` | 额外模块请求（可含 `<pkg>/client` 子路径） |

`client.js` 的模板使用 `window.__ModuleLoader__.load({id, factory})` 注册 factory；实际资料见 `dsh-client-modules` 的 lazy-CJS 模块表。

slot 名 `conversation.composer.dock` 已在 `dsh-client-ui-conversation/src/client/apply.ts` 中确认：它是 `conversation.composer.bar` 的子 slot，kind=list，scope=session。注册 API `ctx.slots.register` 的完整约束本次仍未审计。

## 踩过的坑

- slot 名称在版本间变化，硬编码旧名称会静默失败。
- 插件安装成功但 Client 模块未加载，页面无变化。
- 缺少 locale/icon，插件列表显示异常。
- 客户端代码没有清理逻辑，热更新后重复注册。
- 没有在真实会话中验证，只看了安装日志。

## 科研延伸：OSWorld：真实桌面环境里的 GUI Agent

> 论文：**OSWorld: Benchmarking Multimodal Agents in Real Computer Environments（NeurIPS 2024）**，[原文](https://arxiv.org/abs/2404.07972)。
>
> **核心发现**：369 个真实桌面任务；人类完成 72.36%，最佳模型仅 12.24%，主要瓶颈是 GUI grounding 与操作知识。
>
> **与本章的关系**：本章的 slot/组件/渲染验证是插件 UI 的工程问题；OSWorld 说明“能看见”不等于“能点对”。
>
> **可继续研究**：研究桌面浮窗/插件的可操作性与可观测性，以及多应用工作流的失败恢复。
>
> 精读图与 22 章论文地图：[科研前沿索引](../appendices/research-frontier.md)。

## 面试题：插件 UI 安装成功但页面没变化，如何定位？

> 来源：[Harness 工程面试真题](https://leetcode.cn/discuss/post/4020674/harnessmian-shi-zhen-ti-jie-xi-by-chow-2-ck1b/)、[DSH 源码审计](../appendices/dsh-source-audit.md)。

**题目**：用户装了 UI 插件，插件列表能看到，但会话里没有出现组件，怎么排查？

**答题框架图**

```mermaid
flowchart LR
  A["先给结论"] --> B["画机制"] --> C["落到项目"] --> D["讲权衡"]
```

**答题骨架**

1. **先给结论**：按五道门查：安装/启用、Client 模块加载、slot 注册、React 渲染、清理。安装成功只代表第一道门。
2. **画机制**：对照本章图，`dsh.client` 声明 → client-modules 扫描 → `__DSH_BOOT__` → `ModuleLoader` → slot。slot 名、kind、scope 任一不匹配都可能静默失败。
3. **落到本项目**：金宝悬浮窗是独立 WinForms 进程，不是 DSH Client 插件；如果要做插件 UI，应参考 `client.js` 模板和 slot 源码，不要照搬悬浮窗。
4. **讲权衡**：UI 插件要同时验证安装、启用、Client 加载、slot 注册和实际渲染；热更新后还要检查重复注册和清理。

**面试官追问**：`conversation.composer.dock` 是什么？  
**答**：源码确认它是 `conversation.composer.bar` 的子 slot，kind=list、scope=session；注册 API 的完整约束仍需以实际版本为准。

> 完整题目与来源：[面试题索引](../appendices/interview-questions.md)。

## 小结

UI 插件要同时验证**安装、启用、Client 加载、slot 注册、实际渲染**五件事。
