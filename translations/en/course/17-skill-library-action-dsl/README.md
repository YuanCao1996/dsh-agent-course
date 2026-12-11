# 17 Skill Library and Action DSL

## What this chapter answers

- Why should the model not output raw mouse coordinates?
- How should a skill library be designed?
- How can an Action DSL be validated, rolled back and audited?

## Core concepts

```mermaid
flowchart LR
  P[Planner] --> D[Action DSL]
  D --> V[Validator]
  V --> E[Executor]
  E --> O[Observation]
  O --> P
```

| Design | Problem |
|---|---|
| Free-form coordinates | Unverifiable and easy to misclick |
| Free-form shell | Excessive privilege |
| Skill name plus parameters | Verifiable and auditable |
| Skill composition | Expressive but needs orchestration |

![Action DSL](../../../../assets/media/diagrams/chapters-en/17-skill-library-action-dsl.gif)

*Figure: Free coordinates versus a structured Action DSL; whitelist, range, state and rate checks precede fixture execution.*

## References

- [Voyager](https://arxiv.org/abs/2305.16291) (2023-05)
- [Cradle](https://arxiv.org/abs/2403.03186) (2024-03)
- [Code as Policies](https://arxiv.org/abs/2209.07753) (2022-09)

## High-star open-source projects

| Project | Stars | What to borrow |
|---|---:|---|
| [MineDojo/Voyager](https://github.com/MineDojo/Voyager) | ~7.3k | Skill library and reuse |
| [BAAI-Agents/Cradle](https://github.com/BAAI-Agents/Cradle) | ~2.6k | Perception-planning-execution-reflection loop |
| [google-research/google-research](https://github.com/google-research/google-research) | ~40k | Code as Policies subdirectory |

## How this project does it

Jinbao currently does **not** execute real game actions; it produces advice. Simulation actions are restricted to fixture.

A minimal Action DSL:

```json
{ "type": "buy", "item": "Trinity Force" }
```

Validation should check the action whitelist, window/map bounds, state preconditions, and rate/budget limits before execution.

## Related work: Lumine 2's action protocol

Lumine 2 defines each action over a 200 ms window:

```text
dx dy wheel + six 33 ms key chunks
```

Actions are fixed-length and structured, and invalid actions are not partially executed. This is easier to validate than free-form mouse coordinates.

Jinbao currently gives advice only. If the Action DSL expands inside a fixture, borrow the time-window + chunking + validation design rather than raw coordinates.

- [Lumine 2 case study](https://yuancao1996.github.io/dsh-agent-course/en/lumine2-case-study.html)

## Pitfalls

- Coordinates ignore resolution and window scaling.
- Skill parameters have no type validation.
- Failed actions have no rollback or retry policy.
- Only actions are logged, not execution results.
- Testing against a real client instead of fixture crosses the safety boundary.

## Summary

Action DSL reduces the action space and makes actions verifiable and auditable.
