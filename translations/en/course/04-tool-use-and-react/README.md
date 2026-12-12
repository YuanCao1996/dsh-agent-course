# 04 Tool Use and ReAct

## What this chapter answers

- How should a tool's input/output contract be designed?
- How are observations fed back, and how do you prevent the model from “writing” them?
- What do you do when the model picks the wrong tool, passes bad arguments, or the tool fails?
- How should parallel calls, read/write dependencies and idempotency be designed?
- Why do tool calls need stop conditions and safety boundaries?

## Core concepts

A tool is a constrained capability, not "let the model run arbitrary code":

```text
name: coach_reply
description: Submit one coaching reply
input:  { text: string }
output: { ok: boolean }
```

```mermaid
sequenceDiagram
  participant M as Model
  participant H as Harness
  participant T as Tool
  M->>H: Thought + Action
  H->>T: Execute
  T-->>H: Observation
  H-->>M: Observation in context
```

![ReAct and tool contract](../../../../assets/media/diagrams/chapters-en/04-tool-use-and-react.gif)

*Figure: Thought and action are separated by the tool contract; Observation is a real tool result.*

### A complete tool-call trace

| Stage | What happens | Engineering check |
|---|---|---|
| 1. Proposal | Model emits `name + arguments` | Is the tool in the registry? Is the JSON parseable? |
| 2. Validation | Schema, required fields, enums, ranges, permissions | Return a structured error; do not execute side effects |
| 3. Execution | Timeout, retry, idempotency key, concurrency | Reads may parallelize; writes serialize or become idempotent |
| 4. Observation | Real result, error code, truncation flag, source | Never model-written; truncate or page oversized output |
| 5. Next step | Model continues or stops | Stop on repeated failure, no progress, or budget exhaustion |

A common bug is wrapping a failed tool call as “done for you.” **Failure must be fed back as failure**, otherwise the model continues on a false fact.

### Tool contract checklist

| Field | Question | Anti-pattern |
|---|---|---|
| `name` | Unique, readable, action-oriented | `do_stuff` |
| `description` | When to use / not use / boundaries | “Queries information” |
| `input schema` | Types, required, enums, ranges, formats | Arguments in free text |
| `output schema` | Success/failure structure and error codes | A single string |
| `timeout` | When is it failed, and what then? | Wait forever |
| `idempotency` | Can retry duplicate a purchase/broadcast? | No idempotency key |
| `permissions` | Who can call it, on which resources? | Tool decides its own permission |
| `return policy` | Which fields reach the model vs logs only | Secrets/raw privacy in context |

### Four rules for observations

1. **Real**: only from tool execution, never host/model invention.
2. **Structured**: success/failure, error code, retryability, source and timestamp.
3. **Bounded**: truncate, page or summarize long output and mark `truncated`.
4. **Traceable**: key claims point back to tool name, arguments and returned snippet.

### Wrong tool, bad arguments, tool errors

| Problem | First move | Do not |
|---|---|---|
| Wrong tool | Tighten descriptions, route tools, shrink candidates | Only add “choose correctly” |
| Missing/bad args | Schema validation with field-level errors | Silently fill defaults |
| Timeout | Timeout, retry/degrade, tell the model “unavailable” | Retry forever |
| Empty result | Separate “no result” from “call failed” | Invent a result |
| Duplicate side effect | Idempotency key, dedupe, serialize writes | Auto-retry non-idempotent writes |
| Untrusted output | Treat as data, check injection, isolate | Treat tool output as system instructions |

### Reads, parallelism and idempotency

- Multiple **read-only** tools can run in parallel, but respect backend limits and result-merge order.
- Writes either serialize or use idempotency keys to avoid duplicate effects on retry.
- Dependent calls must not be parallelized; build/check the dependency DAG first.
- Return order is not causality; the model should not assemble facts by “who returned first.”

### Tool-call metrics

Tool-selection accuracy, schema pass rate, tool success/error rate, retry/degrade rate, p95 call latency, duplicate-side-effect rate, observation truncation rate. Always read them with task success: a successful call is not a successful task.

## References

- [ReAct](https://arxiv.org/abs/2210.03629) (2022-10)
- [Toolformer](https://arxiv.org/abs/2302.04761) (2023-02)
- [Code as Policies](https://arxiv.org/abs/2209.07753) (2022-09)
- [anthropics/claude-cookbooks](https://github.com/anthropics/claude-cookbooks) (~56k stars)

## High-star open-source projects

| Project | Stars | What to borrow |
|---|---:|---|
| [ysymyth/ReAct](https://github.com/ysymyth/ReAct) | ~4.3k | Thought/Action/Observation format |
| [langchain-ai/langgraph](https://github.com/langchain-ai/langgraph) | ~46k | Tool nodes and state graphs |
| [microsoft/autogen](https://github.com/microsoft/autogen) | ~62k | Multi-agent tool use |
| [anthropics/claude-cookbooks](https://github.com/anthropics/claude-cookbooks) | ~56k | Tool-use, evals and observability recipes |

## How this project does it

Jinbao exposes structured coaching capabilities instead of arbitrary mouse coordinates:

- `coach_reply`: submit a coaching reply.
- `coach_sessions`: inspect sessions.
- `coach_replay`, `coach_stop_replay`, `coach_resume_replay`: replay controls.

`cloud-agent.mjs` compresses game state into `current_match_state`, `equipment_decision` and `client_context`. `auto-coach.mjs` decides when to trigger, whether advice is duplicate, and whether validity/backpressure should suppress publishing.

## Pitfalls

- Not validating tool results lets the model cite non-existent items or augments.
- No output budget leads to 413 responses from the gateway.
- Duplicate triggers cause repeated broadcasts.
- Not distinguishing facts from candidates causes the model to treat candidates as owned.
- Ignoring validity windows publishes stale advice.

## Research Extension: Toolformer and learned tool invocation

> Paper: **Toolformer: Language Models Can Teach Themselves to Use Tools** (NeurIPS 2023, [arXiv:2302.04761](https://arxiv.org/abs/2302.04761)).

**Key finding**: the model learns self-supervised when to insert API calls and what arguments to pass, using the call result to reduce language-modeling loss.

**Relation to this chapter**: the chapter focuses on contracts and observation feedback; Toolformer asks whether the invocation decision itself can be learned from data.

**Open question**: study abstention — refusing to call when evidence is insufficient instead of hallucinating arguments.

> Featured figures and the 22-chapter map: [Research frontier](../../appendices/research-frontier.md).

## Interview Question: How does function calling work, and what do you do when the model picks the wrong tool or arguments?

> Source: [ByteDance Agent interview](https://raw.githubusercontent.com/youngyangyang04/llm-master/refs/heads/main/docs/interview/llm/20260506bytedance.md), [tool-calling interview guide](https://github.com/bcefghj/ai-agent-interview-guide).

**Question**: The model does not execute functions. What does it actually produce, and how do you make tool calls reliable?

**Answer skeleton**
1. **Conclusion**: the model emits a structured `name + arguments`; the host parses, validates, executes, and writes a tool result back. Execution authority stays in the application.
2. **Mechanism**: use the chapter figure: Thought → Action is separated by a tool contract (JSON Schema, permissions, timeout, error semantics). Observation must be a real result.
3. **Project**: Jinbao exposes structured coach/query tools, not free shell or mouse coordinates. It enforces a whitelist and schema validation, returns errors to the model for retry, and rejects high-risk actions.
4. **Trade-offs**: vague descriptions cause misselection; too many tools consume context and need routing/grouping. Parallel calls need dependency checks; writes need idempotency or serialization.

**Follow-up**: What if the model invents a tool?  
**Answer**: The executor only accepts the registry; unknown tools are blocked. Schema and descriptions reduce hallucination, but never assume 100% correctness.

**Follow-up 2: What if tool output is untrusted?**  
**Answer**: Treat tool output as **data**, not instructions. Separate system instructions, user input and tool output; gate high-risk side effects through host permissions/approval; bound length, check injection and mark provenance.

> Full index: [Interview questions](../../appendices/interview-questions.md).

## Summary

Tool use is about a smaller action space, strict contracts and explicit stop conditions, not more model freedom.
