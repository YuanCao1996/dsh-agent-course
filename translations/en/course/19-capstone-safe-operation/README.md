# 19 Capstone: Safe Operation

## What this chapter answers

- How do all modules combine into a safe game agent?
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

## Summary

The capstone is not fully automatic LoL. It is a verifiable, stoppable and auditable agent-operation loop inside a controlled fixture.
