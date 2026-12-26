# 11 Evaluation, Regression and Observability

## What this chapter answers

- How do we measure agent quality and build a metric tree?
- What do unit tests, screenshot regression and offline replay each cover?
- What must a trace record, and how do we locate the failing layer?
- How do we tell whether a failure is data, model, tool or UI?
- How should LLM-as-judge and online A/B be used without misleading ourselves?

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

### Metric tree: one north star, a few guardrails

| Layer | Metrics | Purpose |
|---|---|---|
| North star | Effective-advice rate / task success | Did it actually help? |
| Quality | Faithfulness, citation accuracy, human review | Is it trustworthy? |
| Reliability | pass^k, failure/expiry/duplicate rate | Is it stable? |
| Performance | p50/p95/p99 latency, timeout rate | Is it timely? |
| Cost | Tokens/request, model and retrieval cost | Is it affordable? |
| Safety | Over-permission blocks, injection, sensitive data | Did it cross a boundary? |

Pick one north star and 3–5 guardrails. Every metric should point to an actionable fix.

### What a trace must record

`trace_id`/`session_id`, stage/task, input summary (redacted), tool calls and status, model/version/parameters, tokens/latency/cost, output/displayed/valid, and termination reason/error code. Without a trace, you only see “the final sentence is wrong,” not which layer failed.

### Failure attribution

```mermaid
flowchart TD
  F["Failure sample"] --> Q1["Input/capture correct?"]
  Q1 -->|No| D["Data/capture"]
  Q1 -->|Yes| Q2["Retrieval/context contains evidence?"]
  Q2 -->|No| C["Context/retrieval"]
  Q2 -->|Yes| Q3["Model follows the evidence?"]
  Q3 -->|No| M["Model/prompt"]
  Q3 -->|Yes| Q4["UI/broadcast shown?"]
  Q4 -->|No| U["UI/pipeline"]
  Q4 -->|Yes| S["Acceptance/eval-set issue"]
```

Go from data → model → UI, not straight to “change the model.”

### Calibrating LLM-as-judge

Calibrate against human labels and report agreement; freeze judge model/prompt/temperature; swap A/B order to test position bias; use the judge for screening/regression, not as the sole decider for high-risk claims; keep human sampling for key metrics.

### SLOs and alerts

Advice-arrival p95 within the window, effective-advice rate, duplicate rate, safety-block coverage, and cost per request. Alert on user-visible SLOs, not just process liveness.

### Common evaluation failures

Unit-only claims, success-only datasets, single-metric optimization, eval-set leakage, judge bias, and no trace. Fix with replay/screenshot coverage, negative cases, a metric tree, holdouts/time splits, calibration, and a unified trace schema.

### Offline replay vs online A/B

Offline replay is repeatable and cheap, good for regression and diagnosis, but not real distribution. Online A/B reflects real users but has traffic/ethical/rollback cost. Order: offline regression → canary → A/B → full rollout; neither layer replaces the other.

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

**Follow-up 2: Online metrics improve but offline replay fails. How do you investigate?**  
**Answer**: Check whether the eval sets, versions and traffic distributions match; look for online leakage, changed metric definitions, or a canary covering only easy traffic. An offline regression usually signals a deterministic issue that short-term online metrics should not hide.

> Full index: [Interview questions](../../appendices/interview-questions.md).

## Case study: lay the ruler open too

This chapter argues that LLM-as-judge is biased and must be calibrated against human labels. A public, reproducible example is Jinbao's [game-understanding benchmark](https://yuancao1996.github.io/dsh-game-jinbao/) (R6 → R9): instead of one accuracy number, it publishes datasets, labels, prompts, raw outputs from 10 models, judge votes and failure cases.

- **Evaluation is more than a total score**: state 148 frames / 2,960 calls, HUD 20 / 400, augment 118 / 2,360, heroes 7 / 49 titles, decision 10 scenarios / 50 answers + 150 judge votes, plus a 20-frame LoL SR state addendum. Read by capability; there is no meaningful single cross-task leaderboard.
- **Judges err too**: in R9, 100 author-reference labels (single AI annotator, in-sample, 4 scenarios — **not independent human gold**) lifted the judges' majority accuracy from 90% to 92%, but majority unsafe accuracy stayed at 65% and unsafe agreement dropped from 70% to 40%. Do not treat a single LLM judge as an oracle; stabilise definitions with human double-labeling and held-out checks before scaling.
- **Failures must be locatable**: the 328 [case studies](https://yuancao1996.github.io/dsh-game-jinbao/case-study/) expose image, ground truth, 10 models × 2 passes and judge votes. For example, R7's corrected state set removes the duplicated R6 frame, `kda.d` is the weakest HUD field, and pure LoL SR jungle remains 0. Do not report “more state samples” as “jungle is covered.”

Suggested reading order: the “latest valid” table in the [all-rounds overview](https://yuancao1996.github.io/dsh-game-jinbao/), then the [R9 report](https://github.com/YuanCao1996/dsh-game-jinbao/blob/main/docs/benchmarks/round9-decision-calibration-2026-12-26/REPORT.md) for boundaries, then the case studies to inspect concrete failures.

## Summary

Evaluate in layers: function correctness, pipeline reproducibility, screenshot regression and production observability.
