# 03 第一个 DSH 插件

## 本章要回答什么

- 一个最小 DSH 插件由哪些文件组成？
- `package.json`、`cordis.patch.yml`、`index.js` 各自负责什么？
- 安装成功和“能力可用”为什么不是一回事？

## 概念与问题

最小 Bundle：

```text
my-plugin/
├── package.json
├── cordis.patch.yml
└── index.js
```

| 文件 | 作用 |
|---|---|
| `package.json` | 包名、导出、`dsh.bundle.patch`、可选 `dsh.client` |
| `cordis.patch.yml` | 把插件行插入 DSH 配置 |
| `index.js` | Host 入口，通常导出 `apply(ctx, config)` |
| `client.js` | 可选，Client UI |
| `locale/*.json` | 插件标题、描述、详情文档 |
| `icon.svg` | 插件图标 |

![第一个 DSH 插件：文件、安装与验收](../../assets/media/diagrams/chapters/03-first-dsh-plugin.gif)

*图：最小 Bundle 的文件、安装链和四道验收；安装成功不代表能力可用。*

## 参考文献

- DSH 官方插件文档：`dsh-doc` 技能的 `references/plugin-development.md`、`references/host-plugin.md`
- DSH 插件模板：`templates/decoration/`（`package.json`、`cordis.patch.yml`、`index.js`、`client.js`）
- [NanmiCoder/dsh-agent-teams](https://github.com/NanmiCoder/dsh-agent-teams)（约 3.2k star）

## 高赞开源项目

| 项目 | Star | 可借鉴点 |
|---|---:|---|
| [NanmiCoder/dsh-agent-teams](https://github.com/NanmiCoder/dsh-agent-teams) | 约 3.2k | 完整 DSH 插件工程结构、skills、docs、release-notes |
| [microsoft/vscode-extension-samples](https://github.com/microsoft/vscode-extension-samples) | 约 10k | 插件示例如何按能力分目录 |
| [microsoft/autogen](https://github.com/microsoft/autogen) | 约 62k | 插件/扩展的配置与示例组织 |

## 本项目怎么做

金宝不是 DSH 插件，因此本项目没有“插件入口”。如果要把金宝能力插件化，边界应这样切：

```text
插件只负责：
  - 提供数据/工具
  - 注册命令
  - 渲染面板
不负责：
  - 游戏客户端采集
  - 发布升级
  - 真实对局操作
```

### 参考代码片段

`package.json` 的关键字段：

```json
{
  "dsh": {
    "bundle": { "patch": "./cordis.patch.yml" },
    "client": {
      "platform": "web",
      "immediately": true,
      "inject": ["@deepseek-ai/dsh-client-ui-conversation"]
    }
  }
}
```

`cordis.patch.yml`：

```yaml
- insert:
    - id: my-plugin
      name: '@local/my-plugin'
      config: {}
```

`index.js`：

```js
export function apply(ctx, config) {
  // 注册工具、命令或服务
}
```

### 安装验证要看的四件事

1. 插件行是否出现并被启用；
2. 新会话是否加载；
3. Host/Client 是否有诊断报错；
4. 期望的能力是否真的可用。

## 源码对照

> 审计版本：DSH Desktop Runtime `0.2.2-rc.5`，Cordis `4.1.0`。

- `Plugin` 支持函数、类、`{apply}` 对象三种入口（`cordis/src/registry.ts`）；
- `{apply(ctx, config)}` 只是其中一种，不是唯一形式；
- `Config` 是 Standard Schema，在插件启动前由 `resolveConfig()` 校验（`cordis/src/fiber.ts`）；
- 异步配置校验不支持，源码会直接抛 `TypeError`；
- 官方模板的 `package.json` / `cordis.patch.yml` 是“可安装包”的示例，不等于完整 API 清单。

## 踩过的坑

- 插件文件是 UTF-8，但缺少 BOM 时，Windows PowerShell 5 读取中文脚本可能直接解析失败。
- 只写 `index.js` 不写 `locale`/`icon`，插件列表可能没有可读标题或图标。
- 改了 `package.json` 的 `files` 却漏掉 `client.js`，安装后 UI 不出现。
- 安装成功不等于 slot 注册成功；必须在会话里实际看到效果。
- 不同 DSH 版本的 slot 名称可能变化，不要硬编码旧模板。

## 科研延伸：ToolLLM：大规模 API 的工具学习

> 论文：**ToolLLM: Facilitating LLMs to Master 16000+ Real-world APIs（ICLR 2024）**，[原文](https://arxiv.org/abs/2307.16789)。
>
> **核心发现**：构建 16,464 个真实 REST API 的 ToolBench，用 DFSDT 搜索多步 API 调用路径，并训练神经 API 检索器。
>
> **与本章的关系**：本章的插件/工具注册表对应“API 候选集”；工具越多，越需要检索、分组和路径规划。
>
> **可继续研究**：研究小工具集与大工具集的不同路由策略，以及工具描述质量对选择准确率的影响。
>
> 精读图与 22 章论文地图：[科研前沿索引](../appendices/research-frontier.md)。

## 面试题：插件安装成功，但功能没有出现，怎么排查？

> 来源：[Harness 工程面试真题](https://leetcode.cn/discuss/post/4020674/harnessmian-shi-zhen-ti-jie-xi-by-chow-2-ck1b/)、[DSH 源码审计](../appendices/dsh-source-audit.md)。

**题目**：用户说“插件装上了但没效果”，你会按什么顺序定位？

**答题框架图**

```mermaid
flowchart LR
  A["先给结论"] --> B["画机制"] --> C["落到项目"] --> D["讲权衡"]
```

**答题骨架**

1. **先给结论**：把“安装成功”拆成五道门：包可安装、插件行启用、Host 入口加载、Client 模块加载、slot 注册并渲染。任何一道门失败，表现都可能是“没变化”。
2. **画机制**：对照本章图，`package.json` 的 `dsh.bundle.patch` 和 `dsh.client` 是两条路径；Patch 进入 Loader→Fiber→`apply`，Client 声明进入 `__DSH_BOOT__`→`ModuleLoader`。
3. **落到本项目**：金宝不是插件，但同样有“安装/启动/新会话/能力验证”链路；发布包缺文件、overlay 脚本编码错误、slot 名变更，都会表现为“看起来没效果”。
4. **讲权衡**：先查最小可观测证据（插件行、诊断日志、新会话），再查 slot 名/kind/scope；不要一上来改代码。

**面试官追问**：`dsh.client.inject` 是服务注入吗？  
**答**：不是。源码注释明确它是客户端包名依赖，不是 Cordis 服务注入；这是常见误读。

> 完整题目与来源：[面试题索引](../appendices/interview-questions.md)。

## 小结

DSH 插件的关键是**可安装的 Bundle 边界 + 明确的 Host/Client 职责 + 安装后的能力验证**，不是把整个应用塞进一个 `index.js`。
