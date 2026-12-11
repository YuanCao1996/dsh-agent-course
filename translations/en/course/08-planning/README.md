# 08 Planning and Task Decomposition

## What this chapter answers

- How can a complex task be decomposed into executable stages?
- When should the agent plan, and when should it stay silent?
- How do we prevent duplicate, stale or contradictory plans?

## Core concepts

Planning selects a stage, facts, tools and output, plus an expiry condition. It is not a long plan document.

```mermaid
flowchart LR
  T[Trigger] --> P[Stage plan]
  P --> F[Facts]
  F --> M[Model]
  M --> V[Validity check]
  V --> O[Output]
```

| Failure | Result | Mitigation |
|---|---|---|
| Duplicate planning | Contradictory build paths | Record prior plan and skip unchanged states |
| Stale plan | Advice based on old state | Validity window |
| Over-detailed plan | Model cannot execute | Stage goals and constraints only |
| Vague plan | Low-value broadcast | Bind to concrete facts |

![Planning and invalidation](../../../../assets/media/diagrams/chapters-en/08-planning.gif)

*Figure: Stage routing plus dependency fingerprints: reuse a plan only when the fingerprint is unchanged; otherwise invalidate and regenerate.*

## References

- [ReAct](https://arxiv.org/abs/2210.03629) (2022-10)
- [LLM-Planner](https://arxiv.org/abs/2212.04088) (2022-12)
- [Code as Policies](https://arxiv.org/abs/2209.07753) (2022-09)

## High-star open-source projects

| Project | Stars | What to borrow |
|---|---:|---|
| [langchain-ai/langgraph](https://github.com/langchain-ai/langgraph) | ~46k | State graphs and conditional edges |
| [microsoft/autogen](https://github.com/microsoft/autogen) | ~62k | Task orchestration |
| [ysymyth/ReAct](https://github.com/ysymyth/ReAct) | ~4.3k | Interleaved planning and observation |

## How this project does it

`lol-coaching-plan.js` defines stages such as `opening`, `purchase`, `death`, `postAugment`, `coordination` and `enemyChange`. `auto-coach.mjs` owns triggers, priority, deduplication, validity, backpressure and broadcast publishing.

A plan should be a small state machine, not a paragraph the model must remember.

## Pitfalls

- Replanning the six-item build on every purchase produces inconsistent paths.
- Using plans for a panel that is already closed.
- Triggering too often queues model requests and delays advice.
- Not recording the previous plan makes duplicate detection impossible.

## Summary

Planning is a stage machine with facts, expiry and deduplication; plan length is not the goal.
