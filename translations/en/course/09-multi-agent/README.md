# 09 Multi-Agent Collaboration

## What this chapter answers

- When is multi-agent worth the cost?
- How can observer, planner and executor roles be separated?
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

## Summary

Multi-agent systems are for responsibility isolation and parallelism, not for agent count.
