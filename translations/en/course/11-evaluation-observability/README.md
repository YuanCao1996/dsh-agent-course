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

## Summary

Evaluate in layers: function correctness, pipeline reproducibility, screenshot regression and production observability.
