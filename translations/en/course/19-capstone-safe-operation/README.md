# 19 Capstone: Safe Operation

## What this chapter answers

- How do all modules combine into a safe game agent?
- What are the gates for moving from L0 to L1/L2?
- Which capabilities can be automated, and which require human confirmation?
- How do we evaluate the benefit and risk of moving from advice to action?

## Core concepts

```mermaid
flowchart TB
  O[Observer] --> S[State]
  S --> P[Planner]
  P --> D[Action DSL]
  D --> V[Safety validator]
  V --> X[Fixture executor]
  X --> F[Feedback]
  F --> S
  S --> H[Human review]
  H --> P
```

| Level | Capability | Allowed environment |
|---|---|---|
| L0 | Advice only | Real match, read-only data |
| L1 | Advice + one confirmed step | Fixture |
| L2 | Macro skill sequence | Fixture |
| L3 | Short combat micro | Fixture with strict evaluation |
| L4 | Fully automatic match | Not pursued |

![Capability ladder](../../../../assets/media/diagrams/chapters-en/19-capstone-safe-operation.gif)

*Figure: The L0-L4 capability ladder with matching safety gates; this project stays at L0.*

### A Capstone trace

Observe → decide/advice → Action DSL → safety validation → fixture execution → feedback → replay/audit. Each stage has an explicit acceptance check: state completeness, advice evidence, schema/whitelist, approval, execution record, state change, and failure attribution.

### Capability upgrade gates

| Upgrade | Must add | Exit condition |
|---|---|---|
| L0 advice | Data/context/eval | Effective-advice target met |
| L0→L1 | Action DSL, approval, kill switch | Fixture single-step success + human confirmation |
| L1→L2 | Skill sequence, rollback, budget | Macro skills reproducible and reversible |
| L2→L3 | Combat micro, strict eval | Stable short-horizon decisions, controlled misoperation |
| L4 | Full automation | **Not pursued** |

An upgrade is not “feature complete”; it is “failure is controllable.”

### Benefit/risk assessment

User benefit (faster/more accurate), failure cost (reversible? blast radius), verifiability (replay/online), compliance (game/platform rules), and maintenance cost (versions, skills, eval).

### Safety gates and rollback

Global kill switch, per-step confirmation for high risk, idempotent/rollbackable writes, step/time/token budgets, and an audit of action, arguments, result and trace.

### Capstone acceptance checklist

- [ ] Reproducible data (record/replay)
- [ ] Advice grounded and expirable
- [ ] Action DSL schema + whitelist
- [ ] Fixture single-step execution
- [ ] Kill switch/budget/human takeover
- [ ] Replay/screenshot/metrics
- [ ] Failure rollback and audit

Metrics: effective-advice rate, action success, misoperation rate, rollback rate, kill-switch latency, p95 latency, cost, and failure-attribution coverage.

## References

- [Voyager](https://arxiv.org/abs/2305.16291) (2023-05)
- [Cradle](https://arxiv.org/abs/2403.03186) (2024-03)
- [12-Factor Agents](https://github.com/humanlayer/12-factor-agents) (~28k stars)
- [LOLPlay](https://export.arxiv.org/pdf/2611.03685) (2026-11)
- [Embodied Agent Interface](https://arxiv.org/abs/2410.07166) (2024-10)

## High-star open-source projects

| Project | Stars | What to borrow |
|---|---:|---|
| [MineDojo/Voyager](https://github.com/MineDojo/Voyager) | ~7.3k | Skill library, curriculum and memory |
| [BAAI-Agents/Cradle](https://github.com/BAAI-Agents/Cradle) | ~2.6k | General computer-control loop |
| [NanmiCoder/dsh-agent-teams](https://github.com/NanmiCoder/dsh-agent-teams) | ~3.2k | DSH plugin and multi-agent engineering |
| [answers111/LOLPlay](https://github.com/answers111/LOLPlay) | ~15 | LoL tasks and evaluation |

## How this project does it

Jinbao currently stops at **L0: advice only**.

The safe capstone path is: collection/state/memory, advice with evidence, fixture-only Action DSL, offline replay evaluation, single-step execution after human confirmation, then decide whether macro skills are worth adding.

## Related work: Lumine 2 and safe operation levels

Lumine 2 demonstrates the capability ceiling of end-to-end game agents and exposes the safety problems of OS-level input. It is a capability contrast for the capstone, not an operating template.

This project's capstone stays at L0 (advice only) and fixture validation. Moving to L1/L2 requires action validation, human approval, emergency stop and audit first.

- [Lumine 2 case study](https://yuancao1996.github.io/dsh-agent-course/en/lumine2-case-study.html)

## Pitfalls

- Building action before evaluation, so improvement cannot be measured.
- Confusing "can click" with "can win".
- Ignoring compliance: real-client automation is high risk.
- Having no rollback or human takeover.
- Building every capability at once, making failures impossible to localize.

## Research Extension: Lumine 2 and two-timescale memory

> Paper: **Lumine 2: An Open Generalist Agent for Completing Full-Length AAA Games** ([arXiv:2612.02332](https://arxiv.org/abs/2612.02332)).

**Key finding**: raw pixels to keyboard/mouse actions, with a 24-second recent history and multi-minute episodic memory, supports long-horizon progress across 30+ games and full AAA titles.

**Relation to this chapter**: the L0–L4 ladder and safety gates are engineering boundaries; Lumine 2 shows the capability ceiling and the cost of memory and action latency.

**Open question**: combine advice validity with two-timescale memory: short-term for actions, long-term for goals.

> Featured figures and the 22-chapter map: [Research frontier](../../appendices/research-frontier.md).

## Interview Question: Design a real-time game Agent with latency, safety, and graceful degradation.

> Source: [Taotian latency optimization](https://github.com/yuyouyu32/llm-interview), [Tencent Deep Research design](https://github.com/yuyouyu32/llm-interview), [Alibaba Cloud 65 questions](https://developer.aliyun.com/article/1739618).

**Question**: A player event leaves only ~15 seconds, but the model may take 30. What do you do?

**Answer skeleton**
1. **Conclusion**: compute the deadline first, then choose the execution path: deep analysis, fast analysis, or drop. Add caching, parallel tools, timeout/degradation, and backpressure.
2. **Mechanism**: use the chapter figure: L0–L4 capability ladder. The project stays at L0 (advice only); each level needs action validation, human approval, a stop switch, and audit.
3. **Project**: the scheduler uses remaining window and EWMA latency to choose deep/fast/drop; tower advice has 15 s, item advice 90 s; concurrent sessions isolate account/match state while sharing models and knowledge.
4. **Trade-offs**: lower latency may reduce depth; higher accuracy may miss the window. Measure p95 arrival time, expiry rate, duplicate rate, and cost; the seconds are scheduling parameters, not promises.

**Follow-up**: Why not go fully automatic?  
**Answer**: Stronger capability needs stronger boundaries. Real-client automation has account, compliance, and misoperation risks; L4 is explicitly out of scope. Improve L0 quality and verifiability first.

**Follow-up 2: How do you prove L1 is better than L0?**  
**Answer**: Define verifiable goals (advice adoption, single-step success, misoperation rate), compare L0 and L1 in fixture replay, then validate with a small live canary. If the benefit is unclear or failures are uncontrolled, stay at L0.

> Full index: [Interview questions](../../appendices/interview-questions.md).

## Summary

The capstone is not fully automatic LoL. It is a verifiable, stoppable and auditable agent-operation loop inside a controlled fixture.
