# Appendix B: Lumine 2 Case Study

> A research case, not an operating guide. This course does not connect to a real game client and does not recommend copying real-game OS-level keyboard/mouse control.

## What it is

Lumine 2 is an open generalist game agent released by LumineResearch on 2026-11-30:

- Input: 720p gameplay at 5 Hz
- Output: keyboard/mouse actions at 30 Hz
- Model: Qwen3.5-9B
- Memory: SASH two-timescale memory
- Runtime: a single RTX 5090 24GB, real-time inference
- License: Apache 2.0 code; model weights and dataset on Hugging Face
- Technical report: https://arxiv.org/abs/2612.02332

The authors claim full main-story completions in Cyberpunk 2077, Marvel's Spider-Man 2 and other games, plus hours of progress across 35 evaluated games, including 14 unseen titles.

> These are claims from the authors/paper, not independent reproductions by this course.

## Why it belongs in the course

It differs from earlier references such as Voyager, Cradle and MineDojo:

| Dimension | Voyager / Cradle | Lumine 2 |
|---|---|---|
| Environment | Minecraft / desktop | Real 3D AAA games |
| Actions | Skills / keyboard mouse | Raw pixels to keyboard mouse |
| Horizon | Minutes to hours | Full main stories, tens of hours |
| Memory | Skill library / context | SASH two-timescale memory |
| Evaluation | Tasks / benchmarks | Full-game completion + unseen games |

It fills the course's gap around **long-horizon, real-time, cross-game generalization**.

## Architecture

```text
Windows Client
  ├── screen capture
  ├── OS-level keyboard/mouse input
  ├── stop hotkey
  └── execution logs (JSONL)
        │
        ▼
GPU Server
  ├── SASH memory
  ├── real-time inference
  ├── action protocol
  └── OpenAI-compatible API
```

## Design 1: SASH two-timescale memory

SASH maintains:

- the last 24 seconds of frames;
- up to 15 reasoning episodes;
- both within a 128K context window.

It trades off:

```text
keep every frame -> context explosion
keep only summaries -> lose recent action detail
```

Its answer is a combination of short-term frames and longer-term reasoning episodes.

## Design 2: Action protocol

Each action covers 200 ms:

```text
dx dy wheel
+ six 33 ms key chunks
```

The action space includes relative mouse movement, wheel, mouse buttons, letters, numbers, function keys and control keys. Actions are structured and validated; invalid actions are not partially executed.

## Design 3: Adaptive thinking

- Most steps act directly.
- When the situation changes or the plan needs updating, the model emits a thought first.
- The server can force thinking after a long period without it.

This is directly relevant to context budgets, latency/cost trade-offs and rule/model separation.

## Evaluation and data

The authors release:

- 8,788 hours of gameplay data;
- 134 games;
- 35 evaluated games, 14 unseen;
- full main-story completion times;
- single-GPU real-time performance data.

This is closer to real game-agent evaluation than single-task success rates, but it is more expensive and harder to reproduce.

## Lessons for Jinbao and this course

### Worth borrowing

1. Reasoning-episode memory on top of match snapshots.
2. Time-window action chunks in the Action DSL.
3. Mode switching: rules/small models for simple states, larger models for complex states.
4. Execution logs containing frames, decisions, actions and timing.
5. Safety contrast: OS-level input risk supports our fixture-only choice.

### Do not copy

- The end-to-end 9B VLM + 24GB GPU setup.
- OS-level keyboard/mouse control of real games.
- An unauthenticated local server.
- Treating author claims as independent reproduction.

## Safety discussion

The Lumine 2 README warns that OS-level input is not confined to the game window, the server has no authentication and listens on `0.0.0.0` by default, and users should run it in an isolated environment under supervision and follow fair-play rules.

This supports our position:

> Build fixture + fake APIs first; capability does not remove the need for boundaries.

## Questions for discussion

- Can reasoning-episode memory improve Jinbao's long-match advice?
- Should the Action DSL use 200 ms action windows instead of single-step actions?
- How can we evaluate long-horizon task completion without a real client?
- Which metrics can be reproduced, and which must remain author claims?

## References

- [Lumine2 GitHub](https://github.com/LumineResearch/Lumine2) (2026-11-30, ~643 stars)
- [Technical report arXiv:2612.02332](https://arxiv.org/abs/2612.02332)
- [Lumine2 model](https://huggingface.co/LumineResearch/Lumine2)
- [Lumine2 dataset](https://huggingface.co/datasets/LumineResearch/Lumine2-data)
- [SASH architecture](https://github.com/LumineResearch/Lumine2/blob/main/server/docs/ARCHITECTURE.md)
