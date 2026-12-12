# 20 Agent Design Patterns

## What this chapter answers

- Which agent design patterns are worth knowing?
- When should we use a workflow instead of an autonomous agent?
- How do patterns compose, and what is the upgrade gate?
- Which patterns does this project use, and how do we prove the choice?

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

### Pattern selection matrix

| Dimension | Workflow | Agent |
|---|---|---|
| Steps | Fixed, separable | Observe-and-decide |
| Tools | Few, known | Dynamic selection |
| Output | Verifiable/structured | Open exploration |
| Latency | Strict | Longer acceptable |
| Risk | High/irreversible | Low/reversible |
| Cost | Sensitive | Multiple calls acceptable |
| Evaluation | End-to-end assertions | Trajectory/policy evaluation |

### Pattern composition

Routing → parallelization → evaluator-optimizer; orchestrator-workers only when decomposition is dynamic; ReAct only for subtasks that truly need feedback-driven exploration. Patterns are combinable, not mutually exclusive.

### Upgrade gate from workflow to agent

Run a workflow baseline and collect failures; check whether failures concentrate on dynamic next-step/tool selection; confirm an evaluation can compare both; add budget/termination/rollback; compare on the same evaluation set, not a demo.

### Failure modes and metrics

Over-agentification, over-fine routing, missing evaluator, pattern stacking, and calling a workflow an agent. Track task success, p95, cost, duplicate rate, human intervention, failure-attribution coverage, and improvement over baseline. Without a baseline, do not claim “agent is better.”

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

## Research Extension: Reflexion and verbal reinforcement

> Paper: **Reflexion: Language Agents with Verbal Reinforcement Learning** (NeurIPS 2023, [arXiv:2303.11366](https://arxiv.org/abs/2303.11366)).

**Key finding**: the agent summarizes failures in natural language and stores them in episodic memory for later attempts, improving behavior without weight updates.

**Relation to this chapter**: the chapter compares workflow and Agent patterns; Reflexion is a research prototype of the evaluator + memory pattern.

**Open question**: measure reflection quality — when does self-reflection reinforce errors, and how can external verification constrain it?

> Featured figures and the 22-chapter map: [Research frontier](../../appendices/research-frontier.md).

## Interview Question: When should you use a workflow versus an Agent?

> Source: [Anthropic: Building effective agents](https://www.anthropic.com/research/building-effective-agents), [ByteDance Agent interview](https://raw.githubusercontent.com/youngyangyang04/llm-master/refs/heads/main/docs/interview/llm/20260506bytedance.md).

**Question**: Your manager says “add an Agent.” What do you ask first?

**Answer skeleton**
1. **Conclusion**: ask whether the task needs dynamic decisions. Fixed, splittable, verifiable processes should use a workflow; open-ended paths with tool loops need an Agent.
2. **Mechanism**: use the chapter figure: ask “do we really need an Agent?”, then choose workflow, Agent, or not yet. Patterns include chaining, routing, parallelization, orchestrator-workers, evaluator-optimizer, and ReAct.
3. **Project**: Jinbao uses fixed stage routing + a single Agent call + rule validation, not free planning and multi-tool loops. Match state changes fast, advice must be explainable and deduplicated, and real actions stay in the fixture.
4. **Trade-offs**: Agents are flexible but slower, costlier, and less predictable; workflows are controllable but cannot cover open tasks. Choose by predictability, cost, and verifiability, not autonomy.

**Follow-up**: How do you prove an Agent is unnecessary?  
**Answer**: List the fixed steps and deterministic interfaces, build a workflow baseline, and introduce an Agent only if failures concentrate on dynamic next-step selection; compare on the same evaluation set.

**Follow-up 2: How do you use data to prove an Agent beats a workflow?**  
**Answer**: Compare task success, p95, cost, duplicate rate and human intervention on the same tasks/models/budget. If it only improves a demo while raising cost or unpredictability, it is not better.

> Full index: [Interview questions](../../appendices/interview-questions.md).

## Summary

Choose patterns by predictability, cost and verifiability, not by how autonomous they sound.
