# 17 Skill Library and Action DSL

## What this chapter answers

- Why should the model not output raw mouse coordinates?
- What should the Action DSL schema contain?
- How do validation, execution, rollback and audit connect?
- How does a skill library manage versions, preconditions and deprecation?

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

### An action trace

| Stage | What happens | Check |
|---|---|---|
| 1. Plan | Planner selects a skill/action | Exists in the skill library |
| 2. DSL | Emit type + params | Schema valid |
| 3. Validate | Whitelist/range/state/rate/permission | Any failure → reject |
| 4. Preview/dry-run | Simulate high-risk actions | Impact acceptable |
| 5. Execute | Fixture/authorized environment only | Timeout, idempotency, rollback |
| 6. Observe | Result/error code | Did it take effect? |
| 7. Audit | Record action, params, result, trace | Reproducible |

### Action DSL schema

`type`/`skill`, `version`, `params`, `preconditions`, `deadline`, `idempotency_key`, `rollback`, and `risk` (approval requirement).

### Validation layers

Syntax/schema, whitelist, bounds, state, rate/budget, permissions, and risk approval. A DSL is a contract, not a suggestion.

### Skill library entries

Each skill needs name, version, preconditions, parameter schema, execution steps, failure modes, rollback strategy, tests, and supported patch. A skill is a testable asset, not a prompt paragraph.

### Failure and rollback

Bad params → field-level error; preconditions → replan; timeout → abort/retry only if idempotent; partial execution → compensate and record intermediate state; stale skill → deprecate/regenerate; over-permission → reject and alert.

### Metrics and when not to act

Track action success, invalid-action rate, validation rejection, retry/rollback rate, p95, skill coverage, stale-skill hits and audit coverage. Do not enable actions without reliable observation, rollback, permission boundaries and result verification.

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

## Research Extension: Voyager and reusable skills

> Paper: **Voyager: An Open-Ended Embodied Agent with Large Language Models** (TMLR 2024, [arXiv:2305.16291](https://arxiv.org/abs/2305.16291)).

**Key finding**: automatic curriculum, a skill library, and iterative prompting enable open-ended exploration in Minecraft; skills are executable code and can be composed.

**Relation to this chapter**: the Action DSL is a constrained skill library; Voyager shows how reuse and curriculum support long-horizon tasks.

**Open question**: validate skill validity — detect stale or failing skills after environment changes and regenerate them.

> Featured figures and the 22-chapter map: [Research frontier](../../appendices/research-frontier.md).

## Interview Question: Why not let the model output raw mouse coordinates? How do you constrain the action space?

> Source: [tool-calling interview guide](https://github.com/bcefghj/ai-agent-interview-guide), [Alibaba Cloud 65 questions](https://developer.aliyun.com/article/1739618).

**Question**: Letting the model “click here” looks flexible. Why do production systems reject it?

**Answer skeleton**
1. **Conclusion**: raw coordinates are unverifiable, unauditable, and easy to misuse. Use a structured Action DSL and validate whitelist, range, state, and rate before execution.
2. **Mechanism**: use the chapter figure: free coordinates vs structured actions; skill name + parameters + preconditions pass validation before entering the fixture.
3. **Project**: Jinbao only advises and does not act on the real client. If extended, actions must stay in the fixture and include schema, whitelist, range/state checks, failure records, and human approval.
4. **Trade-offs**: a DSL shrinks the action space and loses expressiveness; skill composition restores some but needs orchestration, rollback, and auditing. Lumine 2's fixed 200 ms action windows show why constrained, checkable actions fit real-time games.

**Follow-up**: What if an action fails?  
**Answer**: Record the cause and context; apply idempotent retry/rollback. High-risk actions need dry-run or human confirmation, never silent retry.

**Follow-up 2: What happens when a game patch breaks a skill?**  
**Answer**: Version skills by supported patch; check environment version and preconditions before execution; deprecate broken skills and block calls. Re-verify through replay/tests and regenerate the skill rather than forcing an old one to run.

> Full index: [Interview questions](../../appendices/interview-questions.md).

## Summary

Action DSL reduces the action space and makes actions verifiable and auditable.
