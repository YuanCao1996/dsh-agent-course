# 05 Game Agent Fixture

## What this chapter answers

> Safety boundary: this chapter only covers fixture plus fake LCU/Live APIs. It does not connect to a real client.

- What are the observation, decision and execution loops of a game agent?
- Why use simulation before connecting a real client?
- How does Jinbao go from match data to advice?

## Core concepts

Real LoL matches are non-repeatable, fast-moving and risky to automate. The safe path is:

```mermaid
flowchart LR
  R[Real recording] --> F[Fake LCU/Live]
  F --> W[Controllable fixture window]
  W --> P[Real product logic]
  P --> E[Offline evaluation]
```

The development harness is kept outside the product package:

```text
record-match.mjs  capture real match data and frames
fake-client.mjs   replay LCU/Live from the timeline
fixture.exe       controllable game window
run-sim.mjs       fake client + fixture + real collector
run-full.mjs      fake client + fixture + real main/overlay
```

![Game agent fixture](../../../../assets/media/diagrams/chapters-en/05-game-agent-fixture.gif)

*Figure: Record → fake LCU/Live → fixture → collector inside the local simulation boundary; a running real client aborts the run.*

## References

- [Voyager](https://arxiv.org/abs/2305.16291) (2023-05)
- [Cradle](https://arxiv.org/abs/2403.03186) (2024-03)
- [JARVIS-1](https://arxiv.org/abs/2311.05997) (2023-11)
- [LOLPlay](https://export.arxiv.org/pdf/2611.03685) (2026-11)

## High-star open-source projects

| Project | Stars | What to borrow |
|---|---:|---|
| [MineDojo/Voyager](https://github.com/MineDojo/Voyager) | ~7.3k | Skill library, curriculum, memory |
| [BAAI-Agents/Cradle](https://github.com/BAAI-Agents/Cradle) | ~2.6k | Screenshot/keyboard/mouse/reflection loop |
| [CraftJarvis/JARVIS-1](https://github.com/CraftJarvis/JARVIS-1) | ~417 | Multimodal memory and task decomposition |
| [answers111/LOLPlay](https://github.com/answers111/LOLPlay) | ~15 | LoL task definitions and scoring |
| [MineDojo/MineDojo](https://github.com/MineDojo/MineDojo) | ~2,286 | Open-world agent evaluation |

## How this project does it

Jinbao's real product path is:

```text
collector.mjs -> game-memory.js -> lol-coaching-plan.js
-> cloud/local agent -> auto-coach.mjs -> overlay-state.mjs
```

The collector reads LCU phase/session data, Live Client API data and game frames. The coaching plan selects a stage, memory provides facts, the agent produces advice, and the overlay renders it. The simulation harness reuses the real collector, memory, coaching and overlay logic while replacing the game and APIs.

## Related work: Lumine 2

Lumine 2 (2026-11) is an end-to-end generalist game agent: 720p/5Hz observation, 30Hz keyboard/mouse actions, SASH two-timescale memory, and long-horizon evaluation on full AAA games.

It makes the opposite choice from this project: Lumine 2 operates a real game, while Jinbao only gives advice and restricts actions to a fixture. Treat it as a capability/safety contrast, not a template to copy.

- [Lumine 2 case study](https://yuancao1996.github.io/dsh-agent-course/en/lumine2-case-study.html)
- Technical report: https://arxiv.org/abs/2612.02332

## Pitfalls

- Bot/custom-game Live data may expose only the active player in `allPlayers`, leaving no enemy roster for replay.
- The fake Live API occupies port 2999 and conflicts with a real match.
- The fixture window must stay in the foreground, or screenshots and OCR capture the wrong window.
- Existing hover/selection animations in recorded frames can confuse `card-watch`; freezing frames or isolating highlights helps.
- Overlay scripts with syntax or encoding errors look like "no effect" but actually fail to parse.
- Simulation validates interfaces and regressions, not real-match win rate.

## Summary

The hard part of a game agent is stable collection, reproducible simulation and a verifiable action/evaluation loop, not just generating a sentence of advice.
