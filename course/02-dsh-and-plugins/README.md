# 02 DSH 与插件模型

## 本章要回答什么

- DSH 是什么、不是什么？
- Profile / Bundle / Patch / Host / Client 分别解决什么问题？
- 本项目和 DSH 插件是什么关系？

## 概念与问题

DSH（DeepSeek Harness）是 Agent 的宿主运行时：

- 管理模型、工具、会话、上下文
- 加载插件和 Agent preset
- 把 Host 能力暴露给 Client UI

```mermaid
flowchart TB
  P[Profile] --> B[Bundle]
  B --> Y[cordis.patch.yml]
  B --> H[Host: index.js]
  B --> C[Client: client.js]
  H --> T[Tools / Commands / Services]
  C --> U[UI Slots]
```

| 概念 | 作用 | 常见误解 |
|---|---|---|
| Profile | 用户配置 + 插件环境 | 不是仓库目录 |
| Bundle | 可安装的插件包 | 不是单个 JS 文件 |
| Patch | 声明插件如何插入配置 | 不是 npm script |
| Host | 主进程侧能力 | 不是 UI |
| Client | 浏览器侧 UI | 不是工具实现 |

![DSH 的 Host / Client 与 Profile / Bundle / Patch](../../assets/media/diagrams/chapters/02-dsh-and-plugins.gif)

*图：Host 负责能力，Client 负责呈现；Profile 包含 Bundle，Bundle 用 Patch 把插件插入配置。金宝是独立应用，不是插件包。*

## 参考文献

- [DSH 插件开发文档（本机安装包内）]：`dsh-doc` 技能的 `references/plugin-development.md`
- [DSH Host plugin / Bundle 文档]：`references/host-plugin.md`
- [NanmiCoder/dsh-agent-teams](https://github.com/NanmiCoder/dsh-agent-teams)（约 3.2k star）：真实 DSH 插件仓库

## 高赞开源项目

| 项目 | Star | 可借鉴点 |
|---|---:|---|
| [NanmiCoder/dsh-agent-teams](https://github.com/NanmiCoder/dsh-agent-teams) | 约 3.2k | DSH 插件目录、`.dsh/`、`cordis.patch.yml`、skills、docs |
| [cordiverse/cordis](https://github.com/cordiverse/cordis) | 约 10k | 插件/上下文框架 |
| [microsoft/autogen](https://github.com/microsoft/autogen) | 约 62k | 多 Agent 框架与示例组织 |
| [langchain-ai/langgraph](https://github.com/langchain-ai/langgraph) | 约 46k | Agent 图结构、工具节点 |

## 本项目怎么做

金宝本身是**独立桌面应用**，不是 DSH 插件包。它的 `package.json` 依赖 DSH 运行时包：

```json
{
  "dependencies": {
    "@deepseek-ai/dsh-tools": "0.1.5-rc.2",
    "@deepseek-ai/dsh-llm": "0.1.5-rc.2",
    "@deepseek-ai/dsh-session": "0.1.5-rc.2"
  }
}
```

这意味着：

- 金宝可以把 DSH 当运行时/库使用；
- 但它的插件层、UI、游戏采集和发布流程都是自己的；
- 不应把金宝当成“DSH 插件示例”来读。

### 模块关系

```mermaid
flowchart LR
  DSH[DSH runtime packages] --> J[金宝 main.mjs]
  J --> C[collector]
  J --> A[Agent]
  J --> O[overlay]
```

### 代码片段

依赖层是显式声明的，而不是隐式“全局安装”：

```js
import { createCloudAgent } from './cloud-agent.mjs'
import { createGameMemory } from '../dsh-coach-server/lib/game-memory.js'
```

## 源码对照

> 审计版本：DSH Desktop Runtime `0.2.2-rc.5`，Cordis `4.1.0`，Loader `1.1.0`。完整记录见 [DSH 源码对照审计](../../appendices/dsh-source-audit.md)。

| 结论 | 源码位置 |
|---|---|
| `dsh.bundle.patch` 可以是字符串或字符串数组 | `dsh-package-manifest/src/types.ts` `DshBundleManifest` |
| `dsh.bundle` 还有 `platforms`、`listedByDefault` | 同上 |
| `dsh.client.inject` 是客户端包加载依赖，不是 Cordis 服务注入 | `DshClientManifest` / `parseDshClient()` |
| Host 插件支持函数、类、`{apply}` 对象 | `cordis/src/registry.ts` `Plugin` |

**更正**：早期课程把 `dsh.client.inject` 写成“Client 服务依赖”，这是不准确的。

## 踩过的坑

- 把“应用”当成“插件”：金宝有独立 main、发布包和升级器，不能按插件方式安装。
- 忽略 Profile 隔离：测试插件时污染用户 profile。
- 只看安装成功，不看插件行是否启用、新会话是否加载、Client 是否报错。
- 不同 DSH 版本的 slot/API 会变化；文档和真实插件仓库必须一起看。

## 小结

DSH 的核心是 Host/Client 插件模型；本项目的核心是独立桌面 Agent 应用。两者要分清，不要把产品的复杂度误当成插件机制。
