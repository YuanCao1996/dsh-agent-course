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

## Research Extension: ReAct, interleaved reasoning and acting

> Paper: **ReAct: Synergizing Reasoning and Acting in Language Models** (ICLR 2023, [arXiv:2210.03629](https://arxiv.org/abs/2210.03629)).

**Key finding**: alternating reasoning traces and actions, with observations fed back, outperforms reasoning-only or acting-only baselines on knowledge-intensive and decision tasks.

**Relation to this chapter**: the chapter's loop is the engineering version of ReAct: observe → decide → act → feedback, plus tool/memory boundaries and termination.

**Open question**: when is extra reasoning worth the latency? Study the trade-off between reasoning depth and timely action under real-time constraints.

> Featured figures and the 22-chapter map: [Research frontier](../../appendices/research-frontier.md).

## Interview Question: What is the essential difference between an Agent and a chatbot?

> Source: [ByteDance Agent interview](https://raw.githubusercontent.com/youngyangyang04/llm-master/refs/heads/main/docs/interview/llm/20260506bytedance.md), [Alibaba Cloud 65 questions](https://developer.aliyun.com/article/1739618).

**Question**: Both call an LLM. Why is one an Agent and the other a chatbot?

**Answer skeleton**
1. **Conclusion**: a chatbot is a single, mostly stateless input-output call. An Agent is goal-driven and closes a loop with tools, memory, feedback, and explicit stopping conditions.
2. **Mechanism**: use the chapter figure: observe → decide → act → feedback, with Context, Tool, and Memory boundaries.
3. **Project**: Jinbao uses the same loop, but its “action” is writing advice to a broadcast/overlay. Real operations are not executed; only the fixture can execute actions. Without termination, the model repeats requests on the same state.
4. **Trade-offs**: more autonomy needs budgets, step limits, approvals, and observability. If a fixed workflow solves the task, do not force an Agent.

**Follow-up**: What are the components of an Agent?  
**Answer**: Planning, memory, and tool use are the classic trio; engineering adds termination, state management, and safety boundaries.

> Full index: [Interview questions](../../appendices/interview-questions.md).

## Summary

The core of an agent is a closed loop with explicit tools, memory boundaries and verifiable stop conditions.
