# 20 Agent Design Patterns

## What this chapter answers

- Which agent design patterns are worth knowing?
- When should we use a workflow instead of an autonomous agent?
- Which patterns does this project actually use?

## Core concepts

Design patterns are reusable control-flow choices:

```mermaid
flowchart TB
  A[Prompt chaining] --> B[Routing]
  B --> C[Parallelization]
  C --> D[Orchestrator-workers]
  D --> E[Evaluator-optimizer]
```

| Pattern | Good for | Not good for |
|---|---|---|
| Prompt chaining | Fixed, separable steps | Open-ended exploration |
| Routing | Clear input categories | Fuzzy category boundaries |
| Parallelization | Independent subtasks | Strongly coupled subtasks |
| Orchestrator-workers | Dynamically decomposable work | Simple single-step tasks |
| Evaluator-optimizer | Clear evaluation criteria | Expensive evaluation |
| ReAct | Acting with feedback | High-risk irreversible actions |

Ask first: does this task really need an agent? A fixed workflow is often cheaper and more reliable.

![Design pattern choice](../../../../assets/media/diagrams/chapters-en/20-agent-design-patterns.gif)

*Figure: Ask whether the task needs an agent, then choose among workflow, agent and 'not yet'.*

## References

- [Building effective agents](https://www.anthropic.com/research/building-effective-agents) (2024-12)
- [ReAct](https://arxiv.org/abs/2210.03629) (2022-10)
- [12-Factor Agents](https://github.com/humanlayer/12-factor-agents) (~28k stars)

## High-star open-source projects

| Project | Stars | What to borrow |
|---|---:|---|
| [langchain-ai/langgraph](https://github.com/langchain-ai/langgraph) | ~46k | Nodes, conditional edges, state graphs |
| [microsoft/autogen](https://github.com/microsoft/autogen) | ~62k | Multi-agent orchestration |
| [humanlayer/12-factor-agents](https://github.com/humanlayer/12-factor-agents) | ~28k | Engineering principles and approvals |
| [ysymyth/ReAct](https://github.com/ysymyth/ReAct) | ~4.3k | Interleaved reasoning and action |

## How this project does it

Jinbao uses a fixed-stage router, one model call and rule-based validity checks:

- `lol-coaching-plan.js`: stage routing
- `auto-coach.mjs`: triggers, priority, dedupe, validity, backpressure
- `cloud-agent.mjs` / `local-agent.mjs`: advice generation
- `overlay-state.mjs`: projection

It deliberately avoids an autonomous free-planning loop because match state changes quickly, advice must be explainable and deduplicated, and real operations are restricted to fixture.

## Pitfalls

- Adding autonomous loops for the appearance of "agency" increases latency and duplicate broadcasts.
- Over-fine routing fails when the state does not match a stage.
- Broadcasting without an evaluator sends wrong advice to users.
- Calling a fixed workflow an agent distorts architecture and cost.

## Summary

Choose patterns by predictability, cost and verifiability, not by how autonomous they sound.
