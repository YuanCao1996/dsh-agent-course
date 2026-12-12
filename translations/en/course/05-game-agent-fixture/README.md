# 05 Game Agent Fixture

## What this chapter answers

> Safety boundary: this chapter only covers fixture plus fake LCU/Live APIs. It does not connect to a real client.

- What are the observation, decision and execution loops of a game agent?
- Why use simulation before connecting a real client?
- What does simulation prove, and what does it not prove?
- What steps does a replay take from recording to report?
- How do you prevent simulation from touching a real client?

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

### A replay trace

| Stage | What happens | Artifact/check |
|---|---|---|
| 1. Record | `record-match.mjs` records LCU/Live timeline and frames | `timeline.jsonl`, timestamps, event types |
| 2. Isolate | Check no real client; start fake LCU/Live and fixture | Port 2999 free, no real process |
| 3. Replay | Fake client advances state from the timeline | Event order, clock, repeat count |
| 4. Run real logic | Real collector/main/overlay consume fake data | Assert `offer/pick/phase`, screenshots |
| 5. Report | Pass/fail, screenshot diff, latency | Reproducible report, not “looks fine” |

The key is **replacing data sources, not product logic**: the collector/plan/overlay under test stay real.

### Simulation test matrix

| Layer | What is fixed | Proves | Does not prove |
|---|---|---|---|
| Unit | Inputs/outputs | Pure functions, parsing, normalization | Real timing, UI |
| Contract | Fake API responses | Fields, error handling | Model quality |
| Replay | Timeline + fake client | Collection, stages, dedupe, advice | Real win rate |
| UI/screenshot | Fixed window/frames | Overlay rendering, OCR regions | Real resolution/performance |
| Live canary | Real client | Real-environment adaptation | Reproducibility, safety |

The lower you go, the closer to reality but the harder to reproduce. Do not pass off one layer's result as another's.

### Safety gates

Before starting:

- **No real client running**; port 2999 conflicts and real data may leak in.
- **Fixture is foreground**; otherwise OCR captures the desktop or another window.
- **Simulation tooling is not in the product package**; no `fake-client`, `fixture`, or automation scripts in releases.
- **No real keyboard/mouse input**; fixture actions affect only the controlled window.
- **Logs are redacted**; player names, chat and screenshots follow privacy rules.

These are not “best practices”; they are the boundary of simulation.

### Four reproducibility controls

| Control | Practice | Purpose |
|---|---|---|
| Clock | Fixed timestep/virtual clock, not raw `Date.now()` | Same timeline every run |
| Random | Fixed seed; fixed model replies or recorded replay | Remove random variance |
| Frames | Step by frame/event, not wall clock | Pause and single-step |
| Input | Timeline hash + fixture version | Confirm the same experiment |

### Common failure modes

Missing players in `allPlayers`, port conflicts, lost foreground, hover/selection animation confusing card OCR, clock drift, stale timelines. Each needs a preflight check or a recorded-version guard.

### Simulation metrics

Replay determinism, assertion pass rate, OCR stability, flake rate, coverage of stages/event types, and full-run latency.

### The sim2real gap

Passing replay does not mean real-world validity: client versions/fields, resolution/DPI/window mode, network/model latency, player distribution, anti-cheat/compliance can all differ. State which layer the report covers; validate with a live canary. See Chapter 18.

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

## Research Extension: Cradle and general computer control

> Paper: **Cradle: Empowering Foundation Agents Towards General Computer Control** ([arXiv:2403.03186](https://arxiv.org/abs/2403.03186)).

**Key finding**: screenshots as input and keyboard/mouse as output form a unified interface; six modules handle planning, memory, and execution, with a 40-minute RDR2 mission and OSWorld evaluations.

**Relation to this chapter**: the fixture aims to reproduce screenshot → action → feedback in a controlled way; Cradle shows both the payoff and the cost of a unified interface.

**Open question**: study sim-to-real and reproducibility — how policies from simulation remain stable on real games and software.

> Featured figures and the 22-chapter map: [Research frontier](../../appendices/research-frontier.md).

## Interview Question: How do you test a nondeterministic Agent?

> Source: [ByteDance Agent interview](https://raw.githubusercontent.com/youngyangyang04/llm-master/refs/heads/main/docs/interview/llm/20260506bytedance.md), [Harness interview questions](https://leetcode.cn/discuss/post/4020674/harnessmian-shi-zhen-ti-jie-xi-by-chow-2-ck1b/).

**Question**: Model outputs vary and game state keeps changing. How do you build repeatable tests?

**Answer skeleton**
1. **Conclusion**: separate model nondeterminism from environment nondeterminism. Freeze the environment with a fixture and fake APIs; freeze the model with mocks, fixed replies, or recorded replay. Assert what is deterministic; evaluate what is not statistically.
2. **Mechanism**: use the chapter figure: record → fake LCU/Live → fixture → collector; refuse to start if a real client is running.
3. **Project**: `record-match.mjs` records a timeline; `fake-client.mjs` replays LCU/Live; `fixture.exe` shows a controlled window; the real collector runs the loop and produces `offer/pick/phase` assertions plus screenshots.
4. **Trade-offs**: simulation proves interfaces, timing, and regressions, not real-match win rate. State what each layer measures and does not measure.

**Follow-up**: Why not test against the real client?  
**Answer**: It is not reproducible, has account/compliance risk, and real input crosses the safety boundary. The fixture is an engineering choice, not a capability compromise.

**Follow-up 2: Does passing replay prove the online system works?**  
**Answer**: No. Replay proves interfaces, timing and regression under fixed input. Client versions, resolution, network, player distribution and compliance can differ. State the coverage and keep a live canary.

> Full index: [Interview questions](../../appendices/interview-questions.md).

## Summary

The hard part of a game agent is stable collection, reproducible simulation and a verifiable action/evaluation loop, not just generating a sentence of advice.
