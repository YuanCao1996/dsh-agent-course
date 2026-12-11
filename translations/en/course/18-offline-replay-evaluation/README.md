# 18 Offline Replay and Evaluation

## What this chapter answers

- How can a real recording reproduce a match?
- How do fake LCU/Live and fixture work together?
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

## Summary

Offline replay proves pipeline reproducibility and recognition/decision regression; it cannot replace real-match outcome validation.
