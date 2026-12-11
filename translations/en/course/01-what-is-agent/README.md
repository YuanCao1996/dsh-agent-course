# 01 What Is an Agent?

## What this chapter answers

- How is an agent different from a longer prompt?
- How do observation, decision, action and feedback form a loop?
- What are the differences between Tool, Context and Memory?

## Core concepts

An agent is a loop, not just a larger prompt:

```mermaid
flowchart LR
  O[Observation] --> D[Decision]
  D --> A[Action]
  A --> O2[New Observation]
  O2 --> D
```

| Concept | Meaning | Common mistake |
|---|---|---|
| Tool | An external capability the agent can call | Treating model text as an executed result |
| Context | Everything sent to the model in one turn | Treating it as permanent memory |
| Memory | Information persisted across turns | Assuming it is automatically in context |

Every agent needs a stopping condition: enough information, a step limit, an unrecoverable error, or a human stop.

![Agent loop](../../../../assets/media/diagrams/chapters-en/01-what-is-agent.gif)

*Figure: The agent loop is not a single answer: tools, context and memory have boundaries, and termination stops the loop.*

## References

- [ReAct](https://arxiv.org/abs/2210.03629) (2022-10)
- [Generative Agents](https://arxiv.org/abs/2304.03442) (2023-04)
- [Agent AI survey](https://arxiv.org/abs/2401.03568) (2024-01)

## High-star open-source projects

| Project | Stars | What to borrow |
|---|---:|---|
| [ysymyth/ReAct](https://github.com/ysymyth/ReAct) | ~4.3k | Thought / Action / Observation loop |
| [joonspk-research/generative_agents](https://github.com/joonspk-research/generative_agents) | ~22k | Memory stream, reflection and planning |
| [MineDojo/Voyager](https://github.com/MineDojo/Voyager) | ~7.3k | LLM planning plus a skill library |

## How this project does it

Jinbao implements the loop with explicit modules:

```text
collector.mjs -> game-memory.js -> lol-coaching-plan.js
-> cloud-agent.mjs / local-agent.mjs -> auto-coach.mjs -> overlay-state.mjs
```

The collector observes LCU, Live Client API and game frames. The coaching plan selects a stage and facts. The cloud or local agent produces advice. The overlay displays the result. Current product behavior is advice-only; fixture actions are restricted to local simulation.

## Pitfalls

- Treating candidate augments as owned augments leads to wrong build advice.
- Attributing a teammate's augment to the player because both use the same champion.
- Assuming more context is always better; prompts have budgets and hard limits.
- Omitting stopping conditions causes repeated model calls and duplicate broadcasts.

## Summary

The core of an agent is a closed loop with explicit tools, memory boundaries and verifiable stop conditions.
