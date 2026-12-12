# 21 MCP and Tool Protocols

## What this chapter answers

- What problem does MCP solve, and how is it different from plain function calling?
- What are Host, Client, Server, Tool, Resource and Prompt?
- What is the lifecycle and capability negotiation of an MCP call?
- How do you choose stdio vs HTTP, and where are the security boundaries?
- How far is this project's tool interface from MCP?

## Core concepts

Tool integration used to be an M×N problem: M models/hosts and N tools, with a custom adapter for each pair. A protocol aims to make it M+N.

MCP (Model Context Protocol) is an open, JSON-RPC-based protocol:

```mermaid
flowchart LR
  H[Host] --> C1[MCP Client]
  C1 <--> S1[MCP Server A]
  H --> C2[MCP Client]
  C2 <--> S2[MCP Server B]
```

| Role | Responsibility |
|---|---|
| Host | Agent runtime: sessions, permissions, model |
| Client | Protocol connector inside the host, one per server |
| Server | Exposes tools, resources or prompts |
| Tool | Callable action with an input/output schema |
| Resource | Readable data such as files or state snapshots |
| Prompt | Reusable prompt template |

### Three MCP capabilities

| Capability | Good for | In this project |
|---|---|---|
| Tools | Queries, computation, actions | Coach queries/replies, replay control |
| Resources | Read-only data | Match snapshots, item/augment data |
| Prompts | Reusable templates | Stage prompts |

### MCP vs function calling vs DSH tools

| Mechanism | Layer | Solves |
|---|---|---|
| OpenAI function calling | Model API | How the model emits a tool call |
| DSH tools | Harness | How the host registers and executes tools |
| MCP | Cross-application protocol | How hosts and servers interoperate |
| JSON-RPC | Message format | Requests, responses, errors, notifications |

MCP does not replace function calling: the model still chooses a tool and arguments; MCP carries the call to an external server.

### A tool contract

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

At minimum: unique name, clear description, input/output schema, error semantics, side-effect declaration, permissions and timeout, and an idempotency/retry policy.

### An MCP call trace

| Stage | What happens | Check |
|---|---|---|
| 1. Initialize | Client connects; versions/capabilities exchanged | Compatibility |
| 2. Discover | `tools/list` / `resources/list` | Schema parseable |
| 3. Select | Host/model selects a tool | Routing/allowlist |
| 4. Call | `tools/call` + arguments | Schema, permission, timeout |
| 5. Return | Structured content/error | Size and error semantics |
| 6. Audit | Record trace/tool/result | Traceable |

### Transport and deployment

stdio for local child-process servers (beware stdout pollution); Streamable HTTP/SSE for remote/multi-client (auth, SSRF, bind address); local HTTP must bind loopback by default. Remote servers need authentication, authorization and rate limits; never put secrets in model context.

### Lifecycle and capability negotiation

Confirm protocol version and capabilities at initialization; refresh cached tool/resource lists; version-check schema changes; define reconnect/state recovery; distinguish notifications from requests.

### Security threat model

Tool poisoning, confused deputy, credential passthrough, SSRF/internal access, local server exposure, and output injection. Defend with description review/signing, per-request authorization, least privilege, host-only secrets, egress allowlists, loopback binding and data/instruction separation.

### Many-tool routing

Group by domain/permission, retrieve candidates instead of sending all schemas, write “when not to use” descriptions, parallelize reads but gate writes, and log selection/failures.

### Failure modes and metrics

stdout log pollution, version/schema incompatibility, duplicate/blurry tool names, oversized output, duplicate writes and public exposure. Track selection accuracy, call success, p95, schema-parse/error rate, injection blocks and connection availability.

![MCP boundary](../../../../assets/media/diagrams/chapters-en/21-mcp-and-tool-protocols.gif)

*Figure: M×N integration collapses into an M+N protocol boundary; Host talks to Client, and Server exposes Tools, Resources and Prompts.*

## References

- [Model Context Protocol specification](https://modelcontextprotocol.io/)
- [Anthropic: Introducing the Model Context Protocol](https://www.anthropic.com/news/model-context-protocol) (2024-11)
- [JSON-RPC 2.0 specification](https://www.jsonrpc.org/specification)
- [OpenAI function calling](https://platform.openai.com/docs/guides/function-calling)
- DSH MCP documentation for the installed version

## High-star open-source projects

| Project | Stars | What to borrow |
|---|---:|---|
| [modelcontextprotocol/servers](https://github.com/modelcontextprotocol/servers) | ~93k | Official reference servers |
| [punkpeye/awesome-mcp-servers](https://github.com/punkpeye/awesome-mcp-servers) | ~99k | MCP server ecosystem index |
| [modelcontextprotocol/python-sdk](https://github.com/modelcontextprotocol/python-sdk) | ~25k | Python SDK and server implementation |
| [langchain-ai/langchain-mcp-adapters](https://github.com/langchain-ai/langchain-mcp-adapters) | ~3.6k | MCP tools in LangChain |

## How this project does it

Jinbao has **no MCP server/client implementation** in the public repository. It uses its own coach service and DSH runtime:

- `tools/dsh-coach-server/lib/index.js`: HTTP/SSE coach service and tool entry points
- `tools/cloud-desktop/cloud-agent.mjs`: cloud-agent context
- `tools/dsh-coach-server/lib/game-memory.js`: match snapshots
- DSH runtime packages: sessions, tools, LLM calls

If it were MCP-enabled:

```text
Match snapshot -> MCP Resource
Item/augment lookup -> read-only MCP Tool
Coach reply -> MCP Tool with side effects and human approval
Stage prompt -> MCP Prompt
```

Safety boundary: do not expose real-client input automation, do not put account credentials in an MCP server, require approval/whitelists for writes, and do not expose a local server on a public interface by default.

## Pitfalls

- Writing logs to stdout breaks JSON-RPC over stdio.
- Server upgrades change tool schemas without capability/version checks.
- Tool descriptions can carry prompt injection.
- Oversized tool outputs consume context or hit transport limits.
- Side-effecting tools without idempotency keys duplicate work on retry.
- A local HTTP/SSE server bound to `0.0.0.0` exposes tools to the LAN.
- Duplicate or vague tool names cause wrong tool selection.

## Research Extension: MCPXKIT and MCP security

> Paper: **MCPXKIT: The Unified Toolkit for Analyzing Model Context Protocol Security** (TDSC 2026, [arXiv:2508.12538](https://arxiv.org/abs/2508.12538)).

**Key finding**: 31 attack methods across direct/indirect tool injection, malicious-user attacks, and LLM-inherent attacks; agents blindly trust tool descriptions and struggle to separate data from instructions.

**Relation to this chapter**: the MCP role/capability analysis needs a security dimension; tool descriptions and tool outputs are both untrusted input.

**Open question**: least-privilege MCP servers, signed tool descriptions, and detection of cross-server chain attacks.

> Featured figures and the 22-chapter map: [Research frontier](../../appendices/research-frontier.md).

## Interview Question: How do MCP and function calling relate, and how do you route and secure many tools?

> Source: [tool-calling interview guide](https://github.com/bcefghj/ai-agent-interview-guide), [ByteDance Agent interview](https://raw.githubusercontent.com/youngyangyang04/llm-master/refs/heads/main/docs/interview/llm/20260506bytedance.md).

**Question**: We already have function calling. Why MCP? How do you choose among hundreds of tools?

**Answer skeleton**
1. **Conclusion**: function calling defines how the model expresses a call; MCP defines how tool capabilities are exposed and connected. They complement each other.
2. **Mechanism**: use the chapter figure: collapse M×N integration into M+N; Host → Client → Server, where Server exposes Tools/Resources/Prompts over stdio or HTTP.
3. **Project**: Jinbao has no MCP Server/Client yet; it uses its own HTTP/SSE coach service and DSH tools. If MCP-ified: match snapshot → Resource, read-only query → Tool, coach reply → side-effecting Tool with approval, stage prompt → Prompt.
4. **Trade-offs**: MCP improves reuse and governance but adds protocol, version, permission, and audit complexity. With many tools, route/group them; do not put hundreds of descriptions in context. Never put secrets in model context; writes need approval and idempotency.

**Follow-up**: Is MCP always better than function calling?  
**Answer**: No. For a single app with a few tools, direct function calling is simpler; use MCP when multiple Hosts need reusable tools with process and permission boundaries.

**Follow-up 2: Why can't a stdio server just use `console.log`?**  
**Answer**: stdio uses stdout for JSON-RPC frames; logs pollute the protocol stream and break parsing. Send logs to stderr or files, and keep protocol output separate from debug output.

> Full index: [Interview questions](../../appendices/interview-questions.md).

## Summary

MCP standardizes tool/resource boundaries. Before adopting it, ask whether the existing interface is enough; after adopting it, add versioning, permissions, auditing and error semantics.
