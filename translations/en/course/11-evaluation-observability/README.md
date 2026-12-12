# 11 Evaluation, Regression and Observability

## What this chapter answers

- How do we measure agent quality?
- What do unit tests, screenshot regression and offline replay each cover?
- How do we locate whether a failure is data, model or UI?

## Core concepts

```mermaid
flowchart TB
  U[Unit tests] --> R[Regression]
  R --> S[Screenshot tests]
  S --> O[Offline replay]
  O --> M[Metrics]
  M --> F[Fix]
```

| Level | Tests | Does not test |
|---|---|---|
| Unit | Pure functions and projections | Real screenshots |
| Regression | Critical paths do not break | Model quality |
| Screenshot | OCR/UI/capture | Decision correctness |
| Offline replay | End-to-end reproducibility | Real-match win rate |
| Production telemetry | Latency, failures, cost | Undefined metrics |

![Evaluation layers](../../../../assets/media/diagrams/chapters-en/11-evaluation-observability.gif)

*Figure: Evaluation climbs from unit tests to online telemetry; each layer answers only its own question.*

## References

- [OpenAI Evals](https://github.com/openai/evals) (~20k stars)
- [lm-evaluation-harness](https://github.com/EleutherAI/lm-evaluation-harness) (~15k stars)
- [Langfuse](https://github.com/langfuse/langfuse) (~38k stars)
- [AgentBench](https://arxiv.org/abs/2308.03688) (2023-08)

## High-star open-source projects

| Project | Stars | What to borrow |
|---|---:|---|
| [openai/evals](https://github.com/openai/evals) | ~20k | Evaluation registry and runner |
| [EleutherAI/lm-evaluation-harness](https://github.com/EleutherAI/lm-evaluation-harness) | ~15k | Standardized model evaluation |
| [langfuse/langfuse](https://github.com/langfuse/langfuse) | ~38k | Traces, cost and latency |
| [THUDM/AgentBench](https://github.com/THUDM/AgentBench) | ~3.8k | Multi-environment agent evaluation |

## How this project does it

Jinbao uses evaluation capture, overlay-state assertions, Node tests, screenshot regression and runtime timeline logs. The two important project commands are:

```bash
npm run test:regression
npm run test:screens
```

These are project verification commands, not runnable examples for this course.

## Related work: Lumine 2's evaluation scale

Lumine 2 reports 35 evaluated games (14 unseen) and full main-story completion times, far larger than typical single-task benchmarks.

That is closer to real game-agent evaluation, but expensive and hard to reproduce. This project uses offline replay, screenshot regression and task assertions: small but repeatable. The two are complementary: capability ceiling versus engineering regression.

- [Lumine 2 case study](https://yuancao1996.github.io/dsh-agent-course/en/lumine2-case-study.html)

## Pitfalls

- Claiming real functionality passed because unit tests passed.
- Screenshot regression missing negative or abnormal-window cases.
- Recording only successes, not failures and context.
- Measuring model latency but not whether the user saw the broadcast.
- Having no fixed fixture, so results are not reproducible.

## Research Extension: τ-bench and pass^k reliability

> Paper: **τ-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains** ([arXiv:2406.12045](https://arxiv.org/abs/2406.12045)).

**Key finding**: LLM-simulated users, domain APIs, and final database states are used for evaluation; pass^k measures consistency over repeated trials. GPT-4o is below 50% task success, with retail pass^8 below 25%.

**Relation to this chapter**: layered evaluation needs a reliability metric; pass^k directly applies to advice/tool-call consistency.

**Open question**: bring pass^k to game agents — is advice stable and non-duplicated when the same event fires repeatedly?

> Featured figures and the 22-chapter map: [Research frontier](../../appendices/research-frontier.md).

## Interview Question: How do you evaluate an Agent system and choose metrics?

> Source: [Taotian Agent interview](https://github.com/yuyouyu32/llm-interview), [ByteDance Agent interview](https://raw.githubusercontent.com/youngyangyang04/llm-master/refs/heads/main/docs/interview/llm/20260506bytedance.md).

**Question**: Your manager asks “is this Agent good?” What metrics do you show?

**Answer skeleton**
1. **Conclusion**: evaluate in layers: unit/regression, screenshot/UI, offline replay, and online telemetry. Each layer answers only its own question.
2. **Mechanism**: use the chapter figure: unit → regression → screenshot → replay → online. Higher layers are closer to reality but harder to reproduce.
3. **Project**: 34 Node tests cover card-name noise, coaching stages, knowledge search, and scheduling; screenshot regression checks OCR/UI; offline replay asserts `offer/pick/phase`; production tracks latency, failures, and cost.
4. **Trade-offs**: LLM-as-judge scales but is biased; calibrate with human samples. Replay cannot prove real win rate. Metrics must localize failures, not collapse into one “accuracy.”

**Follow-up**: Is model latency enough?  
**Answer**: No. The user cares whether advice arrives within the window and is still valid; measure end-to-end p95, expiry rate, duplicate rate, and safety blocks.

> Full index: [Interview questions](../../appendices/interview-questions.md).

## Summary

Evaluate in layers: function correctness, pipeline reproducibility, screenshot regression and production observability.
