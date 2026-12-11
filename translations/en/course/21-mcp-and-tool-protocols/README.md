# 21 MCP and Tool Protocols

## What this chapter answers

- What problem does MCP solve, and how is it different from plain function calling?
- What are Host, Client, Server, Tool, Resource and Prompt?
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

## Summary

MCP standardizes tool/resource boundaries. Before adopting it, ask whether the existing interface is enough; after adopting it, add versioning, permissions, auditing and error semantics.
