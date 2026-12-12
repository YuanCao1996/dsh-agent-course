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

## Research Extension: LLMCompiler and parallel function calling

> Paper: **An LLM Compiler for Parallel Function Calling** (ICML 2024, [arXiv:2312.04511](https://arxiv.org/abs/2312.04511)).

**Key finding**: a planner builds a dependency graph, a task-fetching unit dispatches calls, and an executor runs them in parallel; the paper reports up to 3.7× lower latency, 6.7× cost savings, and ~9% accuracy gains vs ReAct.

**Relation to this chapter**: fixed stage routing is a simplified, predefined DAG; LLMCompiler shows the benefits and scheduling complexity of dynamic DAGs.

**Open question**: deadline-aware planning — choose parallelism, model, and degradation path under a remaining-time budget.

> Featured figures and the 22-chapter map: [Research frontier](../../appendices/research-frontier.md).

## Interview Question: Plan-and-Execute vs ReAct, and when should you use a DAG?

> Source: [ByteDance Fanqie Agent interview](https://raw.githubusercontent.com/youngyangyang04/llm-master/refs/heads/main/docs/interview/llm/bytedance_fanqie_agent_intern_interview.md), [Alibaba Cloud 65 questions](https://developer.aliyun.com/article/1739618).

**Question**: ReAct can lose the big picture on long tasks. What do you change?

**Answer skeleton**
1. **Conclusion**: ReAct replans every step: flexible but prone to drift and token-heavy. Plan-and-Execute creates a plan first, which is more stable for long tasks. A DAG makes dependencies, parallelism, retries, and recovery explicit.
2. **Mechanism**: use the chapter figure: trigger → stage route → plan + dependency fingerprint → validation → reuse or regenerate.
3. **Project**: Jinbao does not use a general DAG; it uses fixed stage routing (opening/purchase/death/postAugment/…) with triggers, deduplication, validity, and backpressure. Fast-changing match state makes fixed stages more controllable.
4. **Trade-offs**: a DAG improves parallelism and recoverability but adds planning/scheduling/state complexity; for simple tasks it may cost an extra model call.

**Follow-up**: What if the plan is wrong halfway?  
**Answer**: Replan only the affected subgraph and keep checkpoints for completed nodes; do not restart the whole task.

> Full index: [Interview questions](../../appendices/interview-questions.md).

## Summary

Planning is a stage machine with facts, expiry and deduplication; plan length is not the goal.
