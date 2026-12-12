# 18 Offline Replay and Evaluation

## What this chapter answers

- How can a real recording reproduce a match?
- How do fake LCU/Live and fixture work together?
- What should the timeline and replay report contain?
- How do we avoid replay overfitting and separate “pipeline passes” from “policy is better”?
- What can offline replay prove, and what can it not?

## Core concepts

```mermaid
flowchart LR
  R[Recording] --> F[Fake LCU/Live]
  F --> X[Fixture window]
  X --> P[Product]
  P --> L[Logs/report]
  L --> E[Evaluate]
```

| Component | Role |
|---|---|
| `timeline.jsonl` | LCU/Live/frame timeline |
| Fake client | Replays LCU/Live |
| Fixture | Displays recorded frames |
| Collector | Real product data collection |
| Report | Offer/pick/phase/screenshot assertions |

![Offline replay](../../../../assets/media/diagrams/chapters-en/18-offline-replay-evaluation.gif)

*Figure: Record once, replay many times: one timeline drives the fake API, fixture, collector and assertions.*

### Minimum timeline schema

`ts`/`seq`, `type` (lcu/live/screenshot/event), `payload` or frame reference, `match_id`/`game_id`, `version`/`schema`, and a content `hash`. The hash confirms two runs used the same experiment.

### Replay assertions and report

Assert phase (`InProgress`), offers (three cards), pick (in offers), UI (overlay text) and timing (advice within the window). A report includes timeline version/hash, environment version, assertion pass/fail, screenshot diff, latency and failure reason.

### Offline metrics

Assertion pass rate, replay determinism (same input, N runs), coverage of stages/events/negative branches, flake rate, replay latency, and stale/duplicate-advice rate.

### Overfitting and holdout

Do not use the recording set for tuning and testing. Keep unseen matches/patches/compositions as a holdout; perturb resolution, window position and frame timing; separate “pipeline passes” (engineering regression) from “policy is better” (needs policy metrics/online validation).

### Failure modes

Happy-path-only replay, missing fields, stale timelines, weak assertions, and claiming win-rate improvements from replay. Fix with negative timelines, recording-time completeness checks, version/hash guards, multi-level assertions, and explicit boundaries.

## References

- [Decision Transformer](https://arxiv.org/abs/2106.01345) (2021-06)
- [CQL](https://arxiv.org/abs/2006.04779) (2020-06)
- [LOLPlay](https://export.arxiv.org/pdf/2611.03685) (2026-11)

## High-star open-source projects

| Project | Stars | What to borrow |
|---|---:|---|
| [kzl/decision-transformer](https://github.com/kzl/decision-transformer) | ~2.8k | Offline sequence policy |
| [aviralkumar2907/CQL](https://github.com/aviralkumar2907/CQL) | ~495 | Offline RL baseline |
| [answers111/LOLPlay](https://github.com/answers111/LOLPlay) | ~15 | Task and automated scoring |

## How this project does it

The development harness lives outside the product in `.tmp/jinbao-sim`:

- `record-match.mjs`: recording
- `fake-client.mjs`: fake LCU/Live
- `fixture.exe`: controllable window
- `run-sim.mjs`: collector loop
- `run-full.mjs`: real main/overlay loop

A replay can assert the augment offer, picked augment, phase and screenshots.

## Related work: Lumine 2's data and replay

Lumine 2 releases 8,788 hours of data across 134 games, plus execution logs with frames, thoughts, actions and timing. This supports offline analysis, replay and policy learning.

This project's offline replay is a small, controlled fixture setup; Lumine 2 is a reference for large-scale real-game logs. Both can answer why a step was taken, at different cost and risk.

- [Lumine 2 case study](https://yuancao1996.github.io/dsh-agent-course/en/lumine2-case-study.html)

## Pitfalls

- Recordings may contain only the active player and no enemy roster.
- Fake Live port 2999 conflicts with a real match.
- The fixture is not foreground, producing black frames.
- Wrong speed or offset misses the card window.
- Using replay results to claim real-match win-rate improvement.

## Research Extension: LOLPlay and real-time game evaluation

> Paper: **LOLPlay: Benchmarking Real-Time Visual Agents in League of Legends** ([arXiv:2611.03685](https://arxiv.org/abs/2611.03685)).

**Key finding**: 36 champion tasks and 82 subgoal checks; the best model reaches 25.0% task success, higher reasoning effort does not help, and some actions execute after the scene has changed.

**Relation to this chapter**: replay focuses on reproducibility; LOLPlay adds timing, subgoal composition, and action validity under a changing scene.

**Open question**: align recording time, inference time, and action-effective time in replay evaluation.

> Featured figures and the 22-chapter map: [Research frontier](../../appendices/research-frontier.md).

## Interview Question: What can offline replay prove, and how do you avoid passing replay off as real-world impact?

> Source: [Taotian Agent interview](https://github.com/yuyouyu32/llm-interview), [ByteDance Agent interview](https://raw.githubusercontent.com/youngyangyang04/llm-master/refs/heads/main/docs/interview/llm/20260506bytedance.md).

**Question**: Your replay produces good results. Does that prove the system works online?

**Answer skeleton**
1. **Conclusion**: replay proves reproducibility, regression safety, and interface timing. It does not prove real-match win rate or user value.
2. **Mechanism**: use the chapter figure: record a timeline once → fake LCU/Live → fixture → collector → report. The same input can be replayed with assertions and screenshots.
3. **Project**: `timeline.jsonl` drives the fake client and fixture; the real collector/main/overlay run the loop; the report asserts `offer/pick/phase` and screenshot regression. The 34 tests are regression tests, not proof of effect.
4. **Trade-offs**: replay can overfit recorded data and miss real distributions. Keep a holdout, add perturbations/counterfactuals, and separate “chain passes” from “policy is better.”

**Follow-up**: How do you show a change is better?  
**Answer**: Offline regression on fixed replay plus a small online A/B; measure effective-advice rate, latency, duplicate rate, and user feedback, not only offline accuracy.

**Follow-up 2: Replay passes but online results are worse. What do you check first?**  
**Answer**: Distribution differences (patch, resolution, champion composition, player behavior), whether the holdout covers real cases, whether assertions only cover happy paths, and whether online latency/display differs from replay.

> Full index: [Interview questions](../../appendices/interview-questions.md).

## Summary

Offline replay proves pipeline reproducibility and recognition/decision regression; it cannot replace real-match outcome validation.
