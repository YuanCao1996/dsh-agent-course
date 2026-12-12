# 02 DSH 与插件模型

## 本章要回答什么

- DSH 是什么、不是什么？
- Profile / Bundle / Patch / Host / Client 分别解决什么问题？
- 一条插件从安装到“能力可用”经过哪些阶段？
- Host-only、Client-only、两者都要，分别适合什么？
- 什么能力不该做成插件？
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

### 一条插件加载 trace

下面是一条**示意链路**，日志名和具体实现以当前 DSH 版本为准。它解释“装上了但没效果”通常卡在哪。

| 阶段 | 发生什么 | 可观测证据 |
|---|---|---|
| 1. 安装 | 包被装进当前 Profile 的依赖环境 | 包文件存在、版本正确 |
| 2. Profile 解析 | Profile 发现已安装的 Bundle | 插件行出现 |
| 3. Patch | 读取 `dsh.bundle.patch`，把插件插入配置 | patch 文件可解析、插件 id 匹配 |
| 4. Loader / Fiber | Loader 加载入口，Fiber 进入 PENDING → LOADING → ACTIVE | 加载日志、Fiber 状态、诊断 |
| 5. Host `apply` | 注册工具、命令或服务 | 工具/命令列表出现 |
| 6. Client 模块 | 若声明了 `dsh.client`，浏览器侧加载模块并注册 slot | Client 模块 200、slot 注册日志 |
| 7. 新会话验收 | 新会话使用该能力，跑一次 smoke test | 能力实际返回结果 |

**任何一步失败，用户看到的都可能是“插件装了但没反应”。** 所以排查顺序要从最小可观测证据往上走，而不是先怀疑模型。

### Host-only、Client-only，还是两者都要

| 形态 | 提供什么 | 适合什么 | 注意 |
|---|---|---|---|
| Host-only | 工具、命令、服务、后台任务 | 数据接入、工具扩展、自动化 | 可以没有 `client.js` |
| Client-only | 面板、主题、slot、交互组件 | 纯 UI 增强、可视化 | 不能替代 Host 工具 |
| Both | Host 能力 + Client 呈现 | 需要“能操作 + 能看见”的功能 | 两边职责要切开，避免状态双写 |

最小插件建议**先做 Host-only**：能注册一个工具并跑通验收，再考虑 UI。不要为了“看起来完整”强行加 Client。

### 什么时候不该做成插件

- 需要独立进程、独立安装器、自动升级和回滚；
- 需要采集本机游戏日志、截图，或操作真实客户端；
- 需要自己的账号体系、服务端和权限模型；
- 生命周期与宿主不一致，宿主退出后还要继续运行。

这些更像**独立应用**，而不是插件。插件的价值是“复用宿主的能力和生命周期”，不是把整个产品塞进 `index.js`。

### 兼容性与迁移

DSH 还在快速演进，插件作者至少要记录四个版本信号：

| 信号 | 为什么重要 | 建议 |
|---|---|---|
| DSH runtime 版本 | Loader / Fiber / slot API 可能变化 | 在 README 和 `package.json` 写清适配范围 |
| Cordis 版本 | 插件入口、Context、生命周期语义 | 与源码审计版本对齐 |
| `dsh.bundle.patch` 形态 | 字符串或字符串数组 | 按实际 manifest 类型解析，不硬编码 |
| `dsh.client` 字段 | `platform`、`inject`、`immediately` 等 | 以当前 manifest 类型和真实插件为准 |

升级 DSH 后，先跑“安装 → 新会话 → 能力 smoke test”，再谈 UI。不要假设旧 slot 名永远存在。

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

## 科研延伸：SWE-agent：接口设计影响 Agent 上限

> 论文：**SWE-agent: Agent-Computer Interfaces Enable Automated Software Engineering（NeurIPS 2024）**，[原文](https://arxiv.org/abs/2405.15793)。
>
> **核心发现**：Agent-Computer Interface（ACI）的反馈格式、命令和错误信息会显著影响 Agent 表现；论文在 SWE-bench 上报告 12.5% pass@1。
>
> **与本章的关系**：DSH 的 Host/Client、插件行、诊断和 slot 也是一种 ACI；本章的“五道门”可以看作接口可观测性。
>
> **可继续研究**：为游戏 Agent 设计专用 ACI：把截图、状态、工具错误变成模型可行动的反馈。
>
> 精读图与 22 章论文地图：[科研前沿索引](../appendices/research-frontier.md)。

## 面试题：如何理解 Agent = Model + Harness？DSH 的 Host/Client 如何体现？

> 来源：[Harness 工程面试真题](https://leetcode.cn/discuss/post/4020674/harnessmian-shi-zhen-ti-jie-xi-by-chow-2-ck1b/)、[DSH 源码对照审计](../appendices/dsh-source-audit.md)。

**题目**：模型决定能力上限，Harness 决定什么？请结合 DSH 的插件模型回答。

**答题框架图**

```mermaid
flowchart LR
  A["先给结论"] --> B["画机制"] --> C["落到项目"] --> D["讲权衡"]
```

**答题骨架**

1. **先给结论**：Harness 是包裹在模型外的执行与治理系统，负责会话、工具、上下文、生命周期、权限和观测；模型决定“能不能”，Harness 决定“能不能稳定工程化”。
2. **画机制**：对照本章图，Host 管模型/工具/会话，Client 管 slot/组件/UI；Profile 包含 Bundle，Bundle 用 Patch 插入插件。
3. **落到本项目**：金宝不是 DSH 插件包，而是把 DSH 当运行时依赖；自己的 `main.mjs` 装配 collector、Agent、overlay、server。插件化边界应只切“数据/工具/命令/面板”，不把游戏采集、发布升级、真实操作塞进插件。
4. **讲权衡**：Host-only 插件可以没有 Client；Client 也可以只做 UI。插件生命周期、配置校验和清理，属于 Harness 的治理职责。

**面试官追问**：怎么验证插件真的生效？  
**答**：不是看安装日志，而是看插件行启用、新会话加载、Host/Client 诊断、能力实际可用；这也是第 03 章的验收清单。

**追问 2：Host-only 插件没有 `client.js`，是不是不完整？**  
**答**：不是。Host-only 只提供工具/命令/服务，完全可以没有 Client。反过来，只有 `client.js` 的插件也只能做 UI，不能替代 Host 能力。先明确插件提供的是“能力”还是“呈现”。

> 完整题目与来源：[面试题索引](../appendices/interview-questions.md)。

## 小结

DSH 的核心是 Host/Client 插件模型；本项目的核心是独立桌面 Agent 应用。两者要分清，不要把产品的复杂度误当成插件机制。
