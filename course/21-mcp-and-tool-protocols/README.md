# 21 MCP 与工具协议

## 本章要回答什么

- MCP 解决什么问题，和普通 function calling 有什么区别？
- Host、Client、Server、Tool、Resource、Prompt 各是什么？
- 一次 MCP 调用的生命周期和能力协商是什么？
- stdio / HTTP 传输怎么选，安全边界在哪？
- 本项目的工具接口离 MCP 还有多远？

## 概念与问题

Agent 接工具的历史问题是 **M×N 集成**：M 个模型/宿主，N 个工具，每个组合都要单独适配。协议的目标是把它收敛成 **M+N**。

MCP（Model Context Protocol）是一个基于 JSON-RPC 的开放协议：

```mermaid
flowchart LR
  H[Host] --> C1[MCP Client]
  C1 <--> S1[MCP Server A]
  H --> C2[MCP Client]
  C2 <--> S2[MCP Server B]
```

| 角色 | 作用 |
|---|---|
| Host | Agent 宿主，管理会话、权限和模型 |
| Client | Host 内的协议连接器，一个 Server 一个 Client |
| Server | 暴露工具、资源或提示词 |
| Tool | 可调用动作，有输入/输出 schema |
| Resource | 可读取的数据，例如文件、状态快照 |
| Prompt | 可复用的提示词模板 |

![MCP：把 M×N 集成收敛成 M+N](../../assets/media/diagrams/chapters/21-mcp-and-tool-protocols.gif)

*图：M×N 集成收敛为 M+N 协议边界；Host 通过 Client 连接 Server，Server 暴露 Tools/Resources/Prompts。*

### MCP 的三种能力

| 能力 | 适合 | 本项目对应 |
|---|---|---|
| Tools | 查询、计算、执行动作 | 教练查询/回复、回放控制 |
| Resources | 只读数据 | 对局快照、装备/强化数据 |
| Prompts | 可复用提示词 | 阶段任务模板 |

### 和 function calling / DSH tools 的区别

| 协议/机制 | 层级 | 解决什么 |
|---|---|---|
| OpenAI function calling | 模型 API | 模型如何输出工具调用 |
| DSH tools | Harness | 宿主如何注册、执行、暴露工具 |
| MCP | 跨应用协议 | 不同 Host 与不同 Server 如何互操作 |
| JSON-RPC | 传输层消息格式 | 请求、响应、错误、通知 |

MCP 不替代 function calling：模型仍然输出“调用哪个工具、参数是什么”，MCP 负责把调用送到外部 Server。

### 一个 Tool 的契约

```json
{
  "name": "get_match_state",
  "description": "Return the current match state summary.",
  "inputSchema": {
    "type": "object",
    "properties": {"matchId": {"type": "string"}},
    "required": ["matchId"]
  }
}
```

一个可用的工具契约至少要有：

- 唯一名称和清晰描述；
- 输入/输出 schema；
- 错误语义；
- 是否有副作用；
- 权限与超时；
- 幂等/重试策略。

### 一条 MCP 调用 trace

| 阶段 | 发生什么 | 检查 |
|---|---|---|
| 1. 初始化 | Client 连接 Server，交换协议版本/能力 | 版本兼容 |
| 2. 发现 | `tools/list` / `resources/list` | schema 是否可解析 |
| 3. 选择 | Host/模型选工具 | 路由/白名单 |
| 4. 调用 | `tools/call` + 参数 | schema、权限、超时 |
| 5. 返回 | 结构化 content/错误 | 大小、错误语义 |
| 6. 审计 | 记录 trace/tool/结果 | 可追溯 |

### 传输与部署

| 传输 | 适合 | 风险 |
|---|---|---|
| stdio | 本地子进程 Server | stdout 被日志污染、进程生命周期 |
| Streamable HTTP/SSE | 远程/多 Client | 认证、网络、SSRF、监听地址 |
| 本地 HTTP | 本机工具 | 默认监听 `0.0.0.0` 会暴露局域网 |

本地 Server 默认只监听 loopback，远程 Server 必须有认证/授权/限流；不要把密钥放进模型上下文。

### 生命周期与能力协商

- 初始化时确认协议版本和 Server 能力；
- 工具/资源列表可能变化，需要缓存失效/刷新；
- 版本升级后 schema 可能不兼容，要做版本检查；
- 连接断开/重连要有状态恢复策略；
- 通知（notifications）和请求（requests）要区分。

### 安全威胁模型

| 威胁 | 例子 | 防御 |
|---|---|---|
| 工具投毒 | 描述里藏指令 | 描述签名/审查/不可信处理 |
| 混淆代理 | Server 用高权限替用户执行 | 每请求鉴权、最小权限 |
| 凭据透传 | 把 token 传给第三方 Server | 不把密钥给模型/Server |
| SSRF/内网访问 | 远程 Server 拉任意 URL | 出口白名单/网络隔离 |
| 本地暴露 | Server 监听 `0.0.0.0` | 默认 loopback + 认证 |
| 输出注入 | 工具返回夹带指令 | 数据/指令分离 |

### 多工具路由

工具上百个时，不能把全部 schema 塞给模型：

- 按领域/权限分组，先选组再选工具；
- 用检索/小模型做候选召回；
- 工具描述写清“何时不用”；
- 只读工具可并行，写工具需审批/幂等；
- 记录工具选择与失败，持续优化描述。

### 失败模式与指标

常见失败：stdout 日志污染 JSON-RPC、版本不兼容、schema 变化、工具名重复、输出过大、写操作重复、Server 暴露公网。指标包括工具选择准确率、调用成功率、p95、错误率、schema 解析失败率、注入拦截率、连接可用性。

## 参考文献

- [Model Context Protocol specification](https://modelcontextprotocol.io/)（官方规范）
- [Anthropic: Introducing the Model Context Protocol](https://www.anthropic.com/news/model-context-protocol)（2024-11）
- [JSON-RPC 2.0 specification](https://www.jsonrpc.org/specification)
- [OpenAI function calling](https://platform.openai.com/docs/guides/function-calling)（官方文档）
- DSH MCP 连接文档（以本机 DSH 安装版本为准）

## 高赞开源项目

| 项目 | Star | 可借鉴点 |
|---|---:|---|
| [modelcontextprotocol/servers](https://github.com/modelcontextprotocol/servers) | 约 93k | 官方参考 Server 集合 |
| [punkpeye/awesome-mcp-servers](https://github.com/punkpeye/awesome-mcp-servers) | 约 99k | MCP Server 生态索引 |
| [modelcontextprotocol/python-sdk](https://github.com/modelcontextprotocol/python-sdk) | 约 25k | Python SDK 与 Server 实现 |
| [langchain-ai/langchain-mcp-adapters](https://github.com/langchain-ai/langchain-mcp-adapters) | 约 3.6k | MCP 工具接入 LangChain |

## 本项目怎么做

目前金宝**没有 MCP Server/Client 实现**（公开仓库中未检索到 MCP 代码）。它使用的是自己的教练服务和 DSH 运行时：

- `tools/dsh-coach-server/lib/index.js`：HTTP/SSE 教练服务与工具入口
- `tools/cloud-desktop/cloud-agent.mjs`：云端 Agent 上下文
- `tools/dsh-coach-server/lib/game-memory.js`：对局快照
- DSH 运行时包：会话、工具、LLM 调用

### 如果要 MCP 化

```text
对局快照 → MCP Resource
装备/强化查询 → MCP Tool（只读）
教练回复 → MCP Tool（有副作用，需人工确认）
阶段提示词 → MCP Prompt
```

安全边界：

- 不暴露真实客户端键鼠操作；
- 不把游戏账号凭据放进 MCP Server；
- 写操作必须有人工审批/白名单；
- 本地 Server 不应默认监听公网。

### 代码片段（示意）

```js
// 说明性片段：注册一个只读工具
server.tool('get_match_state', { matchId: z.string() }, async ({ matchId }) => {
  return { content: [{ type: 'text', text: JSON.stringify(await memory.current(matchId)) }] }
})
```

## 踩过的坑

- 把 `console.log` 写到 stdout，stdio 传输的 JSON-RPC 被日志污染。
- Server 版本升级后工具 schema 变化，Client 没有能力协商/版本检查。
- 工具描述被当成可信内容，实际可能包含 prompt injection。
- 工具输出过大，挤占上下文或触发传输限制。
- 写操作没有幂等键，超时重试导致重复执行。
- 本地 HTTP/SSE Server 监听 `0.0.0.0`，把工具暴露到局域网。
- 工具名重复或语义模糊，模型选错工具。

## 科研延伸：MCPXKIT：MCP 的工具投毒与攻击面

> 论文：**MCPXKIT: The Unified Toolkit for Analyzing Model Context Protocol Security（TDSC 2026）**，[原文](https://arxiv.org/abs/2508.12538)。
>
> **核心发现**：实现并分类 31 种 MCP 攻击，归为直接/间接工具注入、恶意用户攻击、LLM 固有攻击四类；发现 Agent 盲信工具描述、易受文件攻击、难以区分数据与指令。
>
> **与本章的关系**：本章的 MCP 角色/能力/权限分析需要补上安全维度；工具描述和返回数据都是不可信输入。
>
> **可继续研究**：研究 MCP Server 的权限最小化、工具描述签名与跨 Server 的链式攻击检测。
>
> 精读图与 22 章论文地图：[科研前沿索引](../appendices/research-frontier.md)。

## 面试题：MCP 和 Function Calling 是什么关系？多工具如何路由和安全治理？

> 来源：[工具调用面试指南](https://github.com/bcefghj/ai-agent-interview-guide)、[字节 Agent 四面面经](https://raw.githubusercontent.com/youngyangyang04/llm-master/refs/heads/main/docs/interview/llm/20260506bytedance.md)。

**题目**：已经有 Function Calling，为什么还需要 MCP？工具上百个时怎么选？

**答题框架图**

```mermaid
flowchart LR
  A["先给结论"] --> B["画机制"] --> C["落到项目"] --> D["讲权衡"]
```

**答题骨架**

1. **先给结论**：Function Calling 解决“模型怎么表达调用”，MCP 解决“工具能力怎么标准化暴露和连接”；两者互补，不是替代。
2. **画机制**：对照本章图，M×N 集成收敛为 M+N；Host → Client → Server，Server 暴露 Tools/Resources/Prompts，传输可用 stdio/HTTP。
3. **落到本项目**：金宝目前没有 MCP Server/Client，用自有 HTTP/SSE 教练服务和 DSH 工具；如果 MCP 化，对局快照→Resource、只读查询→Tool、教练回复→有副作用 Tool（需确认）、阶段提示词→Prompt。
4. **讲权衡**：MCP 提升复用和治理，但增加协议、版本、权限、审计复杂度；工具多时先做路由/分组，不能把上百个工具描述全塞给模型。安全上禁止把密钥放进模型上下文，写操作要审批/幂等。

**面试官追问**：MCP 一定比 Function Calling 好吗？  
**答**：不一定。单应用、少量工具时直接 Function Calling 更简单；需要跨 Host 复用、独立进程/权限边界时再上 MCP。

**追问 2：stdio Server 为什么不能随便 `console.log`？**  
**答**：stdio 传输用 stdout 承载 JSON-RPC 消息，日志会污染协议流导致解析失败。日志应写 stderr 或文件；Server 要严格区分协议输出和调试输出。

> 完整题目与来源：[面试题索引](../appendices/interview-questions.md)。

## 小结

MCP 的价值是**标准化的工具/资源边界**。引入前先问：现有工具接口是否已经足够？引入后要补的是版本、权限、审计和错误语义，而不只是“多一个协议”。
