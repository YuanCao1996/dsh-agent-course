# 04 Tool Use and ReAct

## What this chapter answers

- How should a tool's input/output contract be designed?
- How are observations fed back to the model?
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

## Summary

Tool use is about a smaller action space, strict contracts and explicit stop conditions, not more model freedom.
