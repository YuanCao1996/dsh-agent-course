# 09 Multi-Agent Collaboration

## What this chapter answers

- When is multi-agent worth the cost?
- How can observer, planner and executor roles be separated?
- How should communication, shared state and tool permissions be designed?
- How do you control recursion, token budgets and failure propagation?
- What consistency and cost risks appear?

## Core concepts

```mermaid
flowchart TB
  R[Router] --> O[Observer]
  R --> C[Coach]
  R --> E[Executor]
  O --> M[Shared memory]
  C --> M
  E --> M
```

| Pattern | Good for | Risk |
|---|---|---|
| Supervisor | One planner with multiple executors | Planner bottleneck |
| Role split | Observe / plan / execute | Inconsistent context |
| Debate | Evaluating alternatives | Cost and slow convergence |
| Team | Long-running collaboration | Complex communication and state |

![Multi-agent topologies](../../../../assets/media/diagrams/chapters-en/09-multi-agent.gif)

*Figure: Four multi-agent topologies; prove the single-agent bottleneck before splitting the team.*

### Prove that one agent is not enough

```mermaid
flowchart TD
  A["Can one agent + tools do it?"] -->|Yes| S["Do not split"]
  A -->|No| B["Is the bottleneck context, responsibility, or parallelism?"]
  B -->|Context| C["Split observation/retrieval"]
  B -->|Responsibility| D["Planner / Worker / Reviewer"]
  B -->|Parallelism| E["Orchestrator + Workers"]
  C --> F["Version shared state"]
  D --> F
  E --> F
```

The gain is isolation and parallelism; the cost is communication, inconsistent context, extra tokens and a larger failure surface. **Without a single-agent baseline, do not claim multi-agent is better.**

### A supervisor trace

| Stage | What happens | Check |
|---|---|---|
| 1. Decompose | Main agent creates a minimal task packet | Goal, inputs, tools, budget, deadline |
| 2. Dispatch | Worker starts with independent context | Do not copy the whole conversation |
| 3. Execute | Worker calls tools and produces a result | Only role-scoped tools |
| 4. Return | Structured result + evidence references | No full reasoning transcript |
| 5. Verify | Main agent/Reviewer checks | Schema, factual consistency |
| 6. Merge | Update shared state | Version and conflict checks |

### Minimum message schema

`task_id`/`parent_id`, `role`, `goal`, `inputs`, `tools`, `budget`, `deadline`, `output_schema`, `status`. Messages must be serializable and auditable; do not pass critical state through natural-language “shouting.”

### Roles and tool permissions

Planner: read-only planning; Worker: minimum tools for its task; Reviewer: read-only plus tests; Orchestrator: scheduling/budget/conflict, not business actions. Enforce permissions at the tool gateway, not only in prompts.

### Budget and recursion control

Set a global token budget and allocate from parent to child; cap recursion depth (e.g. 2) and disallow arbitrary recursion by default; return summaries/evidence rather than full trajectories; paginate tool output; stop spawning at a budget threshold; track ancestor chains to prevent A→B→A loops.

### Failure taxonomy (MAST)

System design (roles, flow, stopping), inter-agent misalignment (withheld/ignored input, task derailment), and task verification (premature/incomplete/incorrect verification). Fixes are structural: topology, structured messages, state versioning, independent review.

### Multi-agent metrics

Task success vs a single-agent baseline, token/cost multiplier, p95 latency, communication rounds/size, worker failure/retry rate, state conflicts/overwrites, and termination reasons.

## References

- [AutoGen](https://arxiv.org/abs/2308.08155) (2023-08)
- [CAMEL](https://arxiv.org/abs/2303.17760) (2023-03)
- [DSH Agent Teams](https://github.com/NanmiCoder/dsh-agent-teams) (~3.2k stars)

## High-star open-source projects

| Project | Stars | What to borrow |
|---|---:|---|
| [microsoft/autogen](https://github.com/microsoft/autogen) | ~62k | Conversation and tool orchestration |
| [camel-ai/camel](https://github.com/camel-ai/camel) | ~18k | Role division and collaboration |
| [NanmiCoder/dsh-agent-teams](https://github.com/NanmiCoder/dsh-agent-teams) | ~3.2k | DSH multi-agent plugin practice |

## How this project does it

Jinbao is currently closer to **one primary agent plus specialized tasks**:

- `cloud-agent.mjs`: cloud model context
- `local-agent.mjs`: local-model agent
- `audience-task-agent.mjs`: audience tasks
- `agent-activity`: process display and activity records
- `auto-coach.mjs`: head-coach scheduling

A future split could be observer, coach, fixture-only executor and offline reviewer. Do not add agents before measuring a single-agent bottleneck.

## Pitfalls

- Multiple agents overwrite the same state.
- Shared context has no version, so agents read stale data.
- Every agent calls a model, multiplying cost.
- Agents trigger each other without a stop condition.
- Adding agents to a simple task makes it slower.

## Research Extension: MAST and multi-agent failure taxonomy

> Paper: **Why Do Multi-Agent LLM Systems Fail?** (NeurIPS 2025 D&B, [arXiv:2503.13657](https://arxiv.org/abs/2503.13657)).

**Key finding**: 1,600+ annotated traces lead to 14 failure modes in 3 categories (system design, inter-agent misalignment, task verification); failure rates range from 41% to 86.7%, and many failures need structural redesign.

**Relation to this chapter**: the chapter asks when to use master-worker, pipeline, debate, or team; MAST explains why multi-agent systems often underperform.

**Open question**: turn MAST into a runtime failure detector; compare adding a Reviewer with changing the communication protocol.

> Featured figures and the 22-chapter map: [Research frontier](../../appendices/research-frontier.md).

## Interview Question: How do you design communication, failures, and token budgets in a multi-agent system?

> Source: [ByteDance Agent interview](https://raw.githubusercontent.com/youngyangyang04/llm-master/refs/heads/main/docs/interview/llm/20260506bytedance.md), [ByteDance Fanqie Agent interview](https://raw.githubusercontent.com/youngyangyang04/llm-master/refs/heads/main/docs/interview/llm/bytedance_fanqie_agent_intern_interview.md).

**Question**: A main agent delegates to sub-agents. How do you avoid timeouts, duplication, and token blowups?

**Answer skeleton**
1. **Conclusion**: the main agent orchestrates and verifies; sub-agents receive minimal task packets. Use messages/events for decoupling, plus timeout, retry, degradation, and result validation.
2. **Mechanism**: use the chapter figure: master-worker, pipeline, debate, and team topologies. Prove a single-agent bottleneck before splitting.
3. **Project**: Jinbao is “one main Agent + specialized tasks” (cloud/local/audience/coach scheduler), not a full team. Shared state needs versioning so agents do not overwrite each other.
4. **Trade-offs**: isolation and parallelism are the gains; communication, inconsistent context, and linear token cost are the price. Cap recursion depth and set a global budget.

**Follow-up**: Do Planner/Worker/Reviewer need the same tools?  
**Answer**: No. Planner sees planning inputs, Worker gets the minimum tools, Reviewer is read-only plus tests; enforce permissions at the tool gateway, not only in the prompt.

**Follow-up 2: How do you stop sub-agents from recursing forever and burning tokens?**  
**Answer**: Global budget with parent allocation, max depth, no arbitrary recursion, minimal task packets, summarized results with evidence refs, paginated tool output, a spawn cutoff at a budget threshold, and ancestor tracking to prevent cycles.

> Full index: [Interview questions](../../appendices/interview-questions.md).

## Summary

Multi-agent systems are for responsibility isolation and parallelism, not for agent count.
